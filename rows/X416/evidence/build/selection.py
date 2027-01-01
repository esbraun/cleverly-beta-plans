"""Record direct source matches and the cases selected for the available budget."""
import re
from pathlib import Path

pattern=re.compile(r"fit_replicates|fit_properties|cell_summary|\b_flags\b|replication\.|evidence\.(properties|inference|replication)|reviewed|_count_kills|checkpoint_file|shard_checkpoints|shard_payloads|\bONCE\b|docs_map|memory_budget|evidence import .*(inference|properties|replication)|summarize_cells|fit_property_rows|cell_summaries")
selected={"memory_budget","replication","study_reading","study_shards","evidence_framework","study_provenance","evidence_property_helpers","property_loops"}
from tests.tiers import tier_of
for path in sorted(Path("tmle/tests/unit").glob("test_*.py")):
    if pattern.search(path.read_text()):
        name=path.stem.removeprefix("test_")
        print("static" if tier_of(path)=="static" else "focused" if name in selected else "outside",path.name)
