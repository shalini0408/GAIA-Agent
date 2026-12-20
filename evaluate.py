"""Resumable local evaluation; per-question timeout, no automatic submission."""
import argparse
import json
import multiprocessing as mp
import time
from config import BASE_URL, ROOT
from tools.file_handler import attachment_kind

ANSWERS_FILE = ROOT / "answers.json"


def load_questions():
    import requests
    response = requests.get(BASE_URL + "/questions", timeout=30)
    response.raise_for_status()
    try:
        items = response.json()
    except ValueError as e:
        raise RuntimeError(f"Question API did not return JSON (HTTP {response.status_code}; "
                           f"content type {response.headers.get('Content-Type')}).") from e
    if not isinstance(items, list) or not items:
        raise RuntimeError("Question API returned no question list.")
    for item in items:
        if not isinstance(item, dict) or not {"task_id", "question"} <= item.keys():
            raise RuntimeError("Invalid question API response.")
    return items


def load_answers(path=ANSWERS_FILE):
    if not path.exists() or not path.read_text().strip():
        return []
    try:
        answers = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        raise RuntimeError(f"{path.name} contains invalid JSON. Back it up and fix it before rerunning.") from e
    if not isinstance(answers, list) or any(not isinstance(x, dict) or
            not {"task_id", "submitted_answer"} <= x.keys() for x in answers):
        raise RuntimeError("Saved answers must be a JSON list of task_id and submitted_answer objects.")
    return answers


def save_answers(answers, path=ANSWERS_FILE):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(list(answers), indent=2, ensure_ascii=False) + "\n")
    temp.replace(path)


def worker(item, sender):
    try:
        from agent import GAIAAgent
        answer = GAIAAgent().answer(item["question"], item["task_id"], item.get("file_name"),
                                    source=item.get("_reference"))
        sender.send(("success", answer))
    except Exception as e:
        sender.send(("error", f"{type(e).__name__}: {e}"))
    finally:
        sender.close()


def run_with_timeout(item, timeout):
    ctx = mp.get_context("spawn")
    receiver, sender = ctx.Pipe(duplex=False)
    process = ctx.Process(target=worker, args=(item, sender))
    process.start()
    sender.close()
    try:
        if receiver.poll(timeout):
            try:
                return receiver.recv()
            except EOFError:
                return "error", "Evaluation worker exited prematurely."
        return "error", f"Question exceeded {timeout}s. No new answer saved."
    finally:
        receiver.close()
        process.join(1)
        if process.is_alive():
            process.terminate()
            process.join(2)
        if process.is_alive():
            process.kill()
            process.join()


def evaluate(args):
    print("Fetching questions from the scoring server...", flush=True)
    questions = load_questions()
    if args.list:
        for i, q in enumerate(questions, 1):
            print(f"{i}. {q['question']} [attachment: {q.get('file_name') or 'none'}]")
        return
    answers = {x["task_id"]: x for x in load_answers()}
    if args.indices:
        if any(i < 1 or i > len(questions) for i in args.indices):
            raise ValueError("Question index out of range.")
        selected = [(i, questions[i-1]) for i in dict.fromkeys(args.indices)]
    else:
        selected = list(enumerate(questions[:args.limit], 1))
    print(f"Questions selected: {len(selected)}; existing saved answers: {len(answers)}", flush=True)
    progress_path = ROOT / "progress.json"
    progress = {str(i): "saved" if item["task_id"] in answers and not args.force
                else "pending" for i, item in selected}

    def record(index, status):
        progress[str(index)] = status
        temp = progress_path.with_suffix(".tmp")
        temp.write_text(json.dumps(progress, indent=2) + "\n")
        temp.replace(progress_path)

    success = failed = skipped = 0
    last = None
    for i, item in selected:
        task_id = item["task_id"]
        if task_id in answers and not args.force:
            record(i, "saved")
            print(f"Skipping question {i}: already saved.")
            skipped += 1
            continue
        if attachment_kind(item.get("file_name")) == "unsupported":
            record(i, "unsupported attachment")
            print(f"Skipping question {i}: unsupported attachment.")
            skipped += 1
            continue
        if last is not None:
            time.sleep(max(0, args.delay - (time.monotonic() - last)))
        print(f"\n{'='*60}\nQuestion {i}: {item['question']}", flush=True)
        record(i, "started")
        start = time.monotonic()
        try:
            status, answer = run_with_timeout(dict(item, _reference=getattr(args, "source", None)), args.timeout)
        except KeyboardInterrupt:
            record(i, "interrupted")
            raise
        last = time.monotonic()
        if status == "success" and str(answer).strip():
            answers[task_id] = {"task_id": task_id, "submitted_answer": str(answer).strip()}
            save_answers(answers.values())
            record(i, "saved")
            success += 1
            print(f"Answer: {answer}\nSaved.")
        else:
            record(i, "timed out" if str(answer).startswith("Question exceeded") else "failed")
            failed += 1
            print(f"Failed: {answer}")
        print(f"Elapsed: {last-start:.1f}s", flush=True)
    print(f"\nEvaluation complete. Generated: {success}; failed: {failed}; skipped: {skipped}; "
          f"total saved: {len(answers)}. Correctness not yet scored.")


if __name__ == "__main__":
    mp.freeze_support()
    p = argparse.ArgumentParser()
    modes = p.add_mutually_exclusive_group()
    modes.add_argument("--indices", nargs="+", type=int)
    modes.add_argument("--limit", type=int)
    p.add_argument("--timeout", type=int, default=150)
    p.add_argument("--delay", type=int, default=8)
    p.add_argument("--force", action="store_true")
    p.add_argument("--source", help="Read an independent reference URL for one text question")
    p.add_argument("--list", action="store_true")
    args = p.parse_args()
    if args.source and (not args.indices or len(args.indices) != 1):
        p.error("--source requires exactly one question index")
    if args.timeout < 30 or args.delay < 0 or (args.limit is not None and args.limit < 1):
        p.error("Use a timeout of at least 30, nonnegative delay and positive limit.")
    evaluate(args)
