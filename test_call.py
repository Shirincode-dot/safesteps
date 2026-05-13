import json
from utils import analyze_emergency

# --- TEST: use any image from your phone or demo_images/ folder ---
IMAGE_PATH = "demo_images/test.jpg"   # <- put ANY photo here first
DESCRIPTION = "I smell gas near the kitchen stove"

print("Sending to Gemma 4...")
print("-" * 40)

result = analyze_emergency(IMAGE_PATH, DESCRIPTION)

print(json.dumps(result, indent=2))
print("-" * 40)
print(f"Risk Level : {result['risk_level'].upper()}")
print(f"Summary    : {result['summary']}")
print(f"Confidence : {result['confidence']}")
print(f"\nImmediate Steps:")
for i, step in enumerate(result['immediate_steps'], 1):
    print(f"  {i}. {step}")
print(f"\nDO NOT:")
for warning in result['avoid_these_actions']:
    print(f"  ⚠ {warning}")
print(f"\nEscalation : {result['escalation']}")