"""Build the course contexts needed by a standalone reference check."""

import subprocess


def build_images(images, selected=None):
    for path, tag in images.items():
        if selected and tag != selected:
            continue
        if subprocess.run(
            ["docker", "image", "inspect", tag], capture_output=True
        ).returncode:
            subprocess.run(["docker", "build", "-t", tag, str(path)], check=True)
