# git clone https://github.com/opendatalab/MinerU.git
# cd MinerU
# uv pip install -e .[all]

#(.venv) PS C:\files\math_rag\MinerU> pip install -e .[core,vllm]


import subprocess
from pathlib import Path
import json


class MinerUExtractor:
    def __init__(self, output_dir: str = "./output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def extract(self, pdf_path: str, effort: str = "high"):
        """
        Extract PDF using MinerU and return structured output paths + metadata
        """

        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        # Run MinerU CLI
        cmd = [
            "mineru",
            "-p", str(pdf_path),
            "-o", str(self.output_dir),
            "-b", "hybrid-engine",
            "-m", "auto",
            "--effort", effort,
            "-f", "true",
            "-t", "true",
            "--image-analysis", "true"
        ]

        print("Running MinerU:", " ".join(cmd))

        process = subprocess.run(cmd, capture_output=True, text=True)

        if process.returncode != 0:
            raise RuntimeError(
                f"MinerU failed:\n{process.stderr}"
            )

        return self._build_result()

    def _build_result(self):
        """
        Collect extracted files and return JSON summary
        """

        result = {
            "markdown_files": [],
            "json_files": [],
            "images": [],
            "base_output": str(self.output_dir)
        }

        # Collect files
        for file in self.output_dir.rglob("*"):
            if file.is_file():
                if file.suffix == ".md":
                    result["markdown_files"].append(str(file))
                elif file.suffix == ".json":
                    result["json_files"].append(str(file))
                elif file.suffix.lower() in [".png", ".jpg", ".jpeg"]:
                    result["images"].append(str(file))

        # Save summary JSON
        summary_path = self.output_dir / "extraction_summary.json"
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=4)

        result["summary_json"] = str(summary_path)

        return result


# -----------------------
# Example usage
# -----------------------
if __name__ == "__main__":
    extractor = MinerUExtractor(output_dir="./output")

    result = extractor.extract(
        pdf_path="app\\files\\Mathematics-a-Complete-Course-With-CXC-Questions-Volume-1.pdf"
    )

    print(json.dumps(result, indent=4))