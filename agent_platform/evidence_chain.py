"""证据链追踪器。"""

import uuid
from typing import Any, Dict, List, Optional

from agent_platform.schemas import Evidence


class EvidenceChain:
    """不可变的证据链记录器，每一步操作都会留下结构化证据。"""

    def __init__(self, task_id: str):
        self.task_id = task_id
        self._records: List[Evidence] = []

    def record(
        self,
        actor_type: str,
        actor_name: str,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any],
        reasoning: Optional[str] = None,
    ) -> Evidence:
        """记录一条证据。"""
        evidence = Evidence(
            step_id=f"{self.task_id}-{len(self._records) + 1}-{uuid.uuid4().hex[:6]}",
            actor_type=actor_type,
            actor_name=actor_name,
            input_data=input_data,
            output_data=output_data,
            reasoning=reasoning,
        )
        self._records.append(evidence)
        return evidence

    def get_chain(self) -> List[Evidence]:
        """获取完整证据链。"""
        return self._records.copy()

    def last(self) -> Optional[Evidence]:
        """获取最近一条证据。"""
        return self._records[-1] if self._records else None

    def __len__(self) -> int:
        return len(self._records)
