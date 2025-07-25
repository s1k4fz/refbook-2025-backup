from agent.book import workflow
import asyncio

async def test_workflow():
    await workflow.init_workflow()

    print(await workflow.generate_book([
        "Quantum Physics",
        "None",
        "Master",
        "Study for half an hour each week"
    ]))

if __name__ == "__main__":
    asyncio.run(test_workflow())
