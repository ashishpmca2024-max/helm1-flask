
import re
import sys
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit("Usage: update_image_tag.py IMAGE_TAG")

image_tag = sys.argv[1]

values_file = Path("mychart/values.yaml")

content = values_file.read_text(encoding="utf-8")

updated, count = re.subn(
    r'(?m)^(\s*tag:\s*).+$',
    lambda match: match.group(1) + f'"{image_tag}"',
    content,
    count=1
)

if count != 1:
    raise SystemExit("Could not find image.tag in values.yaml")

values_file.write_text(updated, encoding="utf-8")

print(f"Updated Helm image tag to: {image_tag}")
