import torch
from diffusers import AutoPipelineForText2Image

MODEL_ID = "stabilityai/sd-turbo"

print("Loading SD-Turbo...")

pipe = AutoPipelineForText2Image.from_pretrained(
    MODEL_ID,
    torch_dtype=torch.float32
)

# CPU-friendly settings
pipe.enable_attention_slicing()

prompt = "a futuristic blue cyberpunk city at night, cinematic lighting, highly detailed"

print("Generating image...")

image = pipe(
    prompt=prompt,
    num_inference_steps=1,
    guidance_scale=0.0,
    height=512,
    width=512
).images[0]

image.save("test_adix_image.png")

print()
print("================================")
print("ADIX IMAGE GENERATION SUCCESS")
print("================================")
print("Saved: test_adix_image.png")