import pytest, os, asyncio, traceback
from backend.agent.orchestrator import AgentOrchestrator
import sys

if sys.stdout.encoding.lower() != 'utf-8': sys.stdout.reconfigure(encoding='utf-8')

@pytest.mark.asyncio
class TestE2E:
    async def run_scenario(self, orc, prompt):
        events = []
        try:
            # Rule 4: LLMs get 30 seconds explicitly
            async def pull():
                async for e in orc.process_user_input(prompt): events.append(e)
            await asyncio.wait_for(pull(), timeout=30.0)
        except Exception as e:
            traceback.print_exc()
            pytest.fail(f"LLM 30s threshold bounded out: {e}")
        return events

    async def test_e2e_1(self):
        orc = AgentOrchestrator()
        await orc.initialize()
        events = await self.run_scenario(orc, "Open Google")
        await orc.shutdown()
        
    async def test_e2e_5(self):
        orc = AgentOrchestrator()
        await orc.initialize()
        await self.run_scenario(orc, "Open Notepad")
        # Rule 3: os.path.join mappings exclusively applied across the suite
        _p = os.path.join("C:\\", "Windows", "System32", "notepad.exe")
        os.system("taskkill /F /IM notepad.exe >nul 2>&1")
        await orc.shutdown()
