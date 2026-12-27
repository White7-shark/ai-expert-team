"""Pick 20 random questions from each public benchmark (fixed seed)."""
import gzip, json, random
import pyarrow.parquet as pq

rng = random.Random(2026)
D = "bench/data/"
coding = [json.loads(l) for l in gzip.open(D + "he.gz", "rt")]
maths = [json.loads(l) for l in open(D + "gsm.jsonl")]
science = pq.read_table(D + "arc.parquet").to_pylist()
sizes = len(coding), len(maths), len(science)

questions, answers = [], {}
for q in rng.sample(coding, 20):
    questions.append({"id": q["task_id"], "kind": "coding", "question": q["prompt"]})
    answers[q["task_id"]] = {"test": q["test"], "name": q["entry_point"]}
for i in rng.sample(range(len(maths)), 20):
    questions.append({"id": f"GSM8K/{i}", "kind": "maths", "question": maths[i]["question"]})
    answers[f"GSM8K/{i}"] = maths[i]["answer"].split("####")[1].strip().replace(",", "")
for q in rng.sample(science, 20):
    options = dict(zip(q["choices"]["label"], q["choices"]["text"]))
    questions.append({"id": q["id"], "kind": "science", "question": q["question"], "options": options})
    answers[q["id"]] = q["answerKey"]
json.dump(questions, open("bench/questions.json", "w"), indent=1)
json.dump(answers, open("bench/answers.json", "w"), indent=1)
print("full sizes:", sizes, "| picked:", len(questions))
