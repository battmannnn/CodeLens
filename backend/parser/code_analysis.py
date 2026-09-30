import ast
import textwrap


def analyze_python_code(source_code: str) -> list[str]:
    """
    Perform deterministic analysis of Python source code.
    """

    source_code = textwrap.dedent(source_code)

    tree = ast.parse(source_code)

    findings = []

    for node in ast.walk(tree):

        if isinstance(node, ast.Return):

            expression = ast.unparse(node.value)

            findings.append(
                f"Return expression: {expression}"
            )

            if isinstance(node.value, ast.BoolOp):
                operator_name = type(node.value.op).__name__

                findings.append(
                    f"Return operator: {operator_name}"
                )

                for index, value in enumerate(node.value.values, start=1):
                    operand = ast.unparse(value)

                    findings.append(
                        f"Return operand {index}: {operand}"
                    )

    return findings