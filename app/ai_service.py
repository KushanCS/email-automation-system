from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

MODEL_NAME = "t5-small"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)


def generate_summary(text: str) -> str:
    if not text or len(text.strip()) < 30:
        return "No meaningful content to summarize."

    # T5 works better when the task is prefixed explicitly
    prompt = "summarize: " + text[:1000]

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=512
    )

    output_ids = model.generate(
        inputs["input_ids"],
        max_length=60,
        min_length=15,
        num_beams=4,
        early_stopping=True
    )

    summary = tokenizer.decode(output_ids[0], skip_special_tokens=True)
    return summary