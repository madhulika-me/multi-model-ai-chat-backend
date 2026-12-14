import asyncio


async def simulated_stream(chunks=None, interrupt_after=None):
    """Yield deterministic text chunks; optionally simulate an interrupted stream."""
    chunks = chunks if chunks is not None else ["Hello", ", ", "world!"]
    for index, chunk in enumerate(chunks):
        if interrupt_after is not None and index >= interrupt_after:
            raise ConnectionError("Stream interrupted before completion.")
        await asyncio.sleep(0)
        yield chunk


async def collect_stream(chunks=None, interrupt_after=None):
    parts = []
    async for chunk in simulated_stream(chunks, interrupt_after):
        parts.append(chunk)
    return "".join(parts)
