# Helpers to build the prompt for the LLM

INSTRUCTION_PREFIX = (
    "You are an expert software engineer who writes production-quality unit tests.\n"
    "Given a single method and metadata, produce a complete unit test class.\n"
    "Be precise, use the requested test framework, include mocks for mockable calls,\n"
    "use Harmony patches (or explain how to patch) for non-mockable calls, and add\n"
    "clear comments where the user should initialize input data or member fields.\n"
)

FRAMEWORK_HINTS = {
    "NUnit (C#)": "Write C# tests using NUnit and Moq (if mocking). Use Harmony for patching non-mockable methods.",
    "xUnit (C#)": "Write C# tests using xUnit and Moq. Use Harmony for patching non-mockable methods.",
    "JUnit (Java)": "Write Java tests using JUnit and Mockito.",
    "pytest (Python)": "Write Python tests using pytest and unittest.mock.",
}

def build_prompt(method_code: str,
                 mockable_calls: str = "",
                 non_mockable_calls: str = "",
                 branches: str = "",
                 exceptions: str = "",
                 parameters: str = "",
                 member_usage: str = "",
                 framework: str = "NUnit (C#)") -> str:
    """
    Build a prompt string for the model.
    Accepts raw text input; the UI will pass multi-line fields.
    """
    prompt = INSTRUCTION_PREFIX
    prompt += f"\n### Desired Test Framework:\n{FRAMEWORK_HINTS.get(framework, framework)}\n\n"
    prompt += "### Method Under Test:\n"
    prompt += method_code.strip() + "\n\n"
    prompt += "### Mockable Calls (comma-separated):\n"
    prompt += (mockable_calls.strip() or "None") + "\n\n"
    prompt += "### Non-Mockable Calls (require patching):\n"
    prompt += (non_mockable_calls.strip() or "None") + "\n\n"
    prompt += "### Metadata:\n"
    prompt += f"- Branches / important conditions: {branches.strip() or 'Unknown'}\n"
    prompt += f"- Exceptions to exercise: {exceptions.strip() or 'None'}\n"
    prompt += f"- Parameters & types: {parameters.strip() or 'Unknown'}\n"
    prompt += f"- Member variables used (fields): {member_usage.strip() or 'Unknown'}\n\n"
    prompt += (
        "### Task:\n"
        "Generate a complete unit test class. Cover all branches/edge cases, include\n"
        "Arrange/Act/Assert sections, use mocks for mockable calls, show Harmony patch\n"
        "template for non-mockable calls (if applicable), and insert comments like\n"
        "'// TODO: Initialize X with ...' where user input is needed.\n\n"
    )
    prompt += "### Unit Test Class:\n"
    return prompt