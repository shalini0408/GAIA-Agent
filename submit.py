"""Optional, explicit submission of generated answers to the official course leaderboard."""
import argparse
from urllib.parse import urlparse
from config import BASE_URL
from evaluate import load_answers


def main():
    import requests
    p = argparse.ArgumentParser()
    p.add_argument("--username", required=True)
    p.add_argument("--space", required=True, help="Your actual public Hugging Face Space code URL")
    p.add_argument("--confirm", action="store_true", help="Actually submit to the public course leaderboard")
    args = p.parse_args()
    url = urlparse(args.space)
    parts = url.path.strip("/").split("/")
    if url.scheme != "https" or url.hostname != "huggingface.co" or len(parts) != 5 or parts[0] != "spaces" or parts[3:] != ["tree", "main"]:
        p.error("Use your actual public https://huggingface.co/spaces/OWNER/SPACE/tree/main URL.")
    answers = load_answers()
    if not answers:
        p.error("No generated answers available.")
    payload = {"username": args.username, "agent_code": args.space, "answers": answers}
    if not args.confirm:
        print(f"Ready to submit {len(answers)} answers for {args.username}. "
              "Add --confirm when your public Space contains the actual agent code.")
        return
    r = requests.post(BASE_URL + "/submit", json=payload, timeout=60)
    r.raise_for_status()
    print(r.json())


if __name__ == "__main__":
    main()
