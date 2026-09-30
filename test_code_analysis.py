from backend.parser.code_analysis import analyze_python_code


source_code = """
def authenticate(self, username, password):
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    return username == "admin" and password_hash
"""


findings = analyze_python_code(source_code)

print("===== CODE ANALYSIS =====")

for finding in findings:
    print(finding)