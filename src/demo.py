import json, os
from pathlib import Path
from src.agent import HospitalFlowAgent, LiveDecisionModel
from src.tools import ClinicTools

def main():
    for failure in (False, True):
        tools = ClinicTools()
        if failure: tools.inject_temporary_failure('reassign_patient')
        key = os.getenv('OPENAI_API_KEY')
        model = LiveDecisionModel(key, os.getenv('OPENAI_MODEL','gpt-4o-mini')) if key else None
        agent = HospitalFlowAgent(tools=tools, model=model)
        cid = 'failure_demo' if failure else 'success_demo'
        proposal = agent.run(cid, 'Reduce the busiest doctor workload if safe.')
        result = agent.approve_transfer(cid, proposal['proposal']['proposal_id'], True) if proposal['status']=='waiting_for_approval' else proposal
        trace = {'mode': 'live' if key else 'mock', 'proposal': proposal, 'result': result, 'history': agent.state_manager.get_state(cid).history}
        print(json.dumps(trace, indent=2))
        if not key:
            path = Path('docs/traces'); path.mkdir(parents=True, exist_ok=True)
            (path / ('temporary_failure_run.json' if failure else 'successful_run.json')).write_text(json.dumps(trace, indent=2))
if __name__ == '__main__': main()
