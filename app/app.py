import os

import gradio as gr
import pandas as pd

import app_logic as L

INTRO = """# Internship Allocation Optimizer
Give each student one project, using their ranked choices. Compare simple and optimal methods, and see **who gets
a good outcome and who doesn't**.

**This is a learning project. It runs on made-up data by default. Never upload real personal data to a public copy
of this app, and use IDs, not names.**"""

ABOUT = """**What this tool is.** A demonstration of matching methods and fairness measures. It does not make
decisions about people, and a real programme would need human review of every result.

**Methods.** *Greedy*: students in list order each take the free project with their highest happiness score.
*Linear (p=1)*: the assignment with the highest total happiness. *Squared, Cubed, Fourth*: the same, but low scores
count more, so the unhappiest students are protected more. *Floor first*: raises the lowest score as far as
possible, then maximises the total.

**Limits.** The default data is made up, and the weights are my choices. With uploaded data, happiness uses
preference points only. Fairness has several definitions, and these numbers don't settle which one a programme
should use. Gradio keeps uploaded files in a temporary folder on the server while the app runs."""

FORMAT_HELP = """**Preferences file** (CSV, one row per choice): `student_id`, `project_id`, `rank` (1 = favourite, up to 5).
**Places file** (CSV, one row per project): `project_id`, `capacity`, and optionally `title`.
Try the sample files `sample_preferences.csv` and `sample_places.csv`. Students are served in the order they first
appear in the preferences file (this only matters for Greedy)."""


def _show(inst, label):
    name, assign = L.run_method(inst, label)
    f = L.summary_numbers(inst, assign)
    table = L.outcome_table(inst, assign)
    ids = [str(s) for s in inst["score"].index]
    return (L.summary_markdown(name, inst, f), table, L.rank_plot(inst, assign, name),
            {"inst": inst, "assign": assign, "name": name},
            gr.update(choices=ids, value=ids[0]), L.save_csv(table))


def run_fake(seed, n, ratio, pop, label):
    return _show(L.make_synthetic(seed, n, ratio, pop), label)


def _read(f):
    path = getattr(f, "name", f)
    if os.path.getsize(path) > 1_000_000:
        raise ValueError("A file is larger than 1 MB.")
    return pd.read_csv(path)


def run_upload(prefs_file, caps_file, label):
    if prefs_file is None or caps_file is None:
        raise gr.Error("Please upload both files.")
    try:
        inst = L.from_csv(_read(prefs_file), _read(caps_file))
    except ValueError as e:
        raise gr.Error(str(e))
    except Exception:
        raise gr.Error("One of the files could not be read as a CSV.")
    return _show(inst, label)


def compare(state):
    if not state:
        raise gr.Error("Run a matching first.")
    return L.compare_all(state["inst"])


def why(state, sid):
    if not state:
        raise gr.Error("Run a matching first.")
    if not sid:
        raise gr.Error("Choose a student.")
    return L.explain(state["inst"], state["assign"], state["name"], sid)


with gr.Blocks(title="Internship Allocation Optimizer") as demo:
    gr.Markdown(INTRO)
    method = gr.Dropdown(choices=L.METHOD_CHOICES, value=L.METHOD_CHOICES[0], label="Method")
    with gr.Tabs():
        with gr.Tab("Fake data"):
            with gr.Row():
                seed = gr.Number(value=42, label="Random seed", precision=0)
                n = gr.Slider(20, 120, value=40, step=5, label="Number of students")
                ratio = gr.Slider(1.0, 2.0, value=1.1, step=0.05, label="Places per student")
                pop = gr.Slider(0.0, 1.5, value=0.5, step=0.05, label="How much students share the same favourites")
            run1 = gr.Button("Run matching", variant="primary")
        with gr.Tab("Upload your own"):
            gr.Markdown(FORMAT_HELP)
            with gr.Row():
                f1 = gr.File(label="Preferences CSV", file_types=[".csv"])
                f2 = gr.File(label="Places CSV", file_types=[".csv"])
            run2 = gr.Button("Run matching", variant="primary")

    summary = gr.Markdown("Press **Run matching** to see the result.")
    with gr.Row():
        table = gr.Dataframe(label="Who got what", interactive=False)
        plot = gr.Plot(label="Outcomes")
    download = gr.File(label="Download the assignment (CSV)")
    state = gr.State()

    gr.Markdown("## Why did this student get this project?")
    with gr.Row():
        student = gr.Dropdown(choices=[], label="Student")
        why_btn = gr.Button("Explain")
    explanation = gr.Markdown()

    gr.Markdown("## Compare all methods on this data")
    cmp_btn = gr.Button("Compare")
    cmp_table = gr.Dataframe(label="Comparison", interactive=False)
    cmp_plot = gr.Plot(label="Average vs unhappiest 10%")

    with gr.Accordion("About this tool and its limits", open=False):
        gr.Markdown(ABOUT)

    outs = [summary, table, plot, state, student, download]
    run1.click(run_fake, [seed, n, ratio, pop, method], outs)
    run2.click(run_upload, [f1, f2, method], outs)
    why_btn.click(why, [state, student], explanation)
    cmp_btn.click(compare, [state], [cmp_table, cmp_plot])

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))
