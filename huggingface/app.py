"""
The project on a free Hugging Face Space: the same API and dashboard as the Docker image.

A free Space must use Gradio on ZeroGPU hardware, so a small Gradio page is added at /demo.
scripts/deploy_hf.py uploads this file. "python -m scripts.deploy_hf --folder" only builds the folder to upload.
"""
import spaces  # must come before the other imports  # isort: skip

import gradio as gr
import uvicorn
from starlette.responses import RedirectResponse
from starlette.routing import Route

from api.main import app

EXAMPLES = ["bought coffee and took a taxi, then paid electrcity bill", "دفعت 100 جنيه في Starbucks",
            "اشتريت خضار ودفعت فاتورة الكهرباء", "paid 200"]


@spaces.GPU
def _unused():
    """ZeroGPU asks for one GPU function. Our model is small and runs on the CPU, so nothing calls it."""


def classify(text):
    if not text or not text.strip():
        return "Please write what you paid for."
    if len(text) > 500:
        return "Please use 500 characters or fewer."
    lines = []
    for expense in app.state.pipeline.predict_multi(text, use_llm=True):
        if expense["category"] is None:
            lines.append(expense["message"])
        else:
            lines.append(f"{expense['category']}  ({expense['original_text']})")
    return "\n".join(lines)


with gr.Blocks(title="Smart Expense Classifier") as demo:
    gr.Markdown("# Smart Expense Classifier\nWrite an expense in Arabic, English or both. "
                "The [full dashboard](/dashboard/) also has voice input.")
    text = gr.Textbox(label="Expense", max_length=500, placeholder="Paid 50 EGP for Uber / دفعت فاتورة الكهرباء")
    button = gr.Button("Classify", variant="primary")
    answer = gr.Textbox(label="Category", lines=3)
    gr.Examples(EXAMPLES, text)
    gr.on([button.click, text.submit], classify, text, answer)

app.router.routes.insert(0, Route("/", lambda request: RedirectResponse("/dashboard/")))
app = gr.mount_gradio_app(app, demo, path="/demo", ssr_mode=False)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=7860, forwarded_allow_ips="*")  # behind the Hugging Face proxy
