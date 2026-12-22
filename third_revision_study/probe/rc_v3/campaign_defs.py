"""Definitions of the frozen campaign worker, without its command-line entry point."""
import pathlib
_s = pathlib.Path(__file__).with_name("campaign_worker.py").read_text()
exec(compile(_s[:_s.index("t0 = time.time()")], "campaign_worker.py", "exec"))
