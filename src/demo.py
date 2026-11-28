import json

from src.agent import HospitalFlowAgent
from src.tools import ClinicTools


def print_result(title, result):
    print("\n" + "=" * 50)
    print(title)
    print("=" * 50)
    print(json.dumps(result, indent=4))


def successful_run():
    tools = ClinicTools()
    agent = HospitalFlowAgent(tools=tools)

    result = agent.run(
        "success_demo",
        "The clinic is busy. Find a possible patient transfer.",
        human_approval=True
    )

    print_result("SUCCESSFUL RUN", result)


def temporary_failure_run():
    tools = ClinicTools()

    # Simulate one temporary failure in the transfer tool.
    tools.inject_temporary_failure("reassign_patient")

    agent = HospitalFlowAgent(tools=tools)

    result = agent.run(
        "failure_demo",
        "The clinic is busy. Find a possible patient transfer.",
        human_approval=True
    )

    print_result("TEMPORARY FAILURE WITH RETRY", result)


def main():
    successful_run()
    temporary_failure_run()


if __name__ == "__main__":
    main()
