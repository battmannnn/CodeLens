
from backend.git_intelligence.git_history import GitHistory

# Analyze the current CodeLens repository
git = GitHistory(".")

print("\n========== REPOSITORY INFO ==========")
print(git.get_repository_info())

print("\n========== RECENT COMMITS ==========")
for commit in git.get_commit_history(limit=5):
    print("\nCommit:", commit["short_hash"])
    print("Author:", commit["author"])
    print("Date:", commit["timestamp"])
    print("Message:", commit["message"])
    print("Changed files:", len(commit["changed_files"]))

print("\n========== LATEST COMMIT ==========")
print(git.get_latest_commit())

print("\n========== GIT INTELLIGENCE TEST PASSED ==========")
