import asyncio
import random
from src.service import claim_next_job, mark_job

running_tasks: set[asyncio.Task] = set()


async def runner(job_id: int):
    await asyncio.sleep(random.uniform(1, 5))
    success = random.random() >= 0.2
    mark_job(job_id, success)
    print(f"Job #{job_id}: Success={success}")


async def queue_worker():
    print("Checking for jobs...")
    while True:
        try:
            while job_id := claim_next_job():
                task = asyncio.create_task(runner(job_id))
                running_tasks.add(task)
                task.add_done_callback(running_tasks.discard)
        except Exception as e:
            print(f"Worker error: {e}")
        await asyncio.sleep(1)
