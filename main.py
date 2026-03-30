"""CLI entrypoint for the report automation pipeline."""

def run(db_path: str, output_dir: str) -> None:
    """Execute the full pipeline: query -> transform -> report."""
    raise NotImplementedError

if __name__ == "__main__":
    run(db_path="data/database.db", output_dir="output")