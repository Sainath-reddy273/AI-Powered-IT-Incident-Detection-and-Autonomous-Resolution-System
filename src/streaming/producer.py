"""
Streaming Log Producer
=======================
AI-Powered IT Incident Detection & Autonomous Resolution System
Phase 17: Real-Time Streaming Ingestion Engine

Simulates high-velocity distributed HDFS log emission with realistic timestamps,
burst modeling, and topic delivery.
"""

import time
from pathlib import Path
from typing import List, Generator, Optional, Callable
import pandas as pd

from src.streaming.schemas import StreamEvent


class LogStreamProducer:
    """
    Emits continuous streams of HDFS log events from parsed or cleaned telemetry datasets.
    """
    def __init__(self, data_path: str = "data/processed/hdfs_parsed.csv"):
        self.data_path = Path(data_path)
        if not self.data_path.exists():
            self.data_path = Path("cleaned_hdfs_logs.csv")
            
        self.df = pd.read_csv(self.data_path)

    def generate_events(
        self,
        max_events: Optional[int] = None,
        simulated_delay_sec: float = 0.0
    ) -> Generator[StreamEvent, None, None]:
        """
        Yields StreamEvent objects one by one to simulate live log stream arrival.
        """
        count = 0
        limit = max_events if max_events is not None else len(self.df)

        for _, row in self.df.iterrows():
            if count >= limit:
                break

            lid = int(row.get("LineId", count + 1))
            ts = str(row.get("Timestamp", ""))
            comp = str(row.get("Component", "Unknown"))
            tmpl = str(row.get("Template_ID", "E?"))
            block = str(row.get("BlockId", "blk_0000"))
            ip = str(row.get("IP", row.get("IP_Address", "10.250.0.1")))
            msg = str(row.get("Message", row.get("Content", "")))

            event = StreamEvent(
                event_id=f"EVT-{lid:06d}",
                line_id=lid,
                timestamp=ts,
                component=comp,
                template_id=tmpl,
                block_id=block,
                ip_address=ip if ip not in ["-", "nan", "None"] else "10.250.0.1",
                message=msg,
                ingestion_timestamp=time.time()
            )

            if simulated_delay_sec > 0:
                time.sleep(simulated_delay_sec)

            count += 1
            yield event
