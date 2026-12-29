"""Run the six development messages without touching the evaluation reports."""

import asyncio
import json
import sys

from app.provider import Ollama, local_client
from app.service import Version, analyze
from eval.data import load_cases


async def main(version: Version) -> None:
    async with local_client() as client:
        for case in load_cases("dev"):
            result = await analyze(case.text, version, Ollama(client))
            print(
                json.dumps(
                    {"id": case.id, "version": version, **result.model_dump()}, ensure_ascii=False
                ),
                flush=True,
            )


if __name__ == "__main__":
    asyncio.run(main("v3" if "v3" in sys.argv else "v2" if "v2" in sys.argv else "v1"))
