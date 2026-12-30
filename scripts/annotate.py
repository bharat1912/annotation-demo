#!/usr/bin/env python3
"""Run Prokka and show only the main steps, in plain words.

Usage: pixi run -e env-prokka annotate [genome.fna]

The full technical output is saved next to the results.
"""
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

genome = Path(sys.argv[1] if len(sys.argv) > 1 else "ecoli_k12.fna")
name = genome.stem
outdir = Path("results/prokka")
screen_log = outdir / f"{name}.screen.txt"
cpus = min(4, os.cpu_count() or 1)

if not genome.is_file():
    print(f"I cannot find the genome file: {genome}")
    print(f"You are in this folder: {Path.cwd()}")
    print("If you have not downloaded the genome yet, run:")
    print("  pixi run -e env-datasets download-genome")
    sys.exit(1)

outdir.mkdir(parents=True, exist_ok=True)


def say(text=""):
    print(text, flush=True)


say(f"Annotating {genome.name} with Prokka, using {cpus} CPU cores.")
say("E. coli takes about 8 minutes on 2 cores. You can leave this running.")
say()

start = time.time()
naming = threading.Event()
finished = threading.Event()


def reassure():
    while not finished.wait(60):
        if naming.is_set():
            say(f"         Still working. {round((time.time() - start) / 60)} min so far.")


threading.Thread(target=reassure, daemon=True).start()

contigs = 0
total = 0
trna = "0"
command = ["prokka", str(genome), "--outdir", str(outdir), "--prefix", name,
           "--cpus", str(cpus), "--force"]
process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, errors="replace")
lines = []
for line in process.stdout:
    lines.append(line)
    if m := re.search(r"Wrote (\d+) contigs totalling (\d+) bp", line):
        contigs = int(m[1])
        say(f"[1 of 5] Reading the genome: {int(m[2]):,} bases in {contigs:,} piece(s)")
    elif m := re.search(r"Found (\d+) tRNAs", line):
        trna = m[1]
    elif m := re.search(r"Found (\d+) rRNAs", line):
        say(f"[2 of 5] Finding RNA genes: {trna} tRNA and tmRNA, {m[1]} rRNA")
    elif m := re.search(r"Found (\d+) CDS", line):
        total = int(m[1])
        say(f"[3 of 5] Finding protein genes: {total:,}")
        say("[4 of 5] Naming the protein genes. This is the longest step.")
        naming.set()
    elif m := re.search(r"There are still (\d+) unannotated CDS left", line):
        done = total - int(m[1])
        if done:
            say(f"         Named {done:,} of {total:,} so far")
    elif "Writing outputs to" in line:
        naming.clear()
        say("[5 of 5] Writing the results")
process.wait()
finished.set()
outdir.mkdir(parents=True, exist_ok=True)
screen_log.write_text("".join(lines))

summary = outdir / f"{name}.txt"
if process.returncode != 0 or not summary.is_file():
    say()
    say("Prokka stopped before it finished. Your genome file is not harmed.")
    say("These are its last lines:")
    say()
    say("".join(lines[-12:]).rstrip())
    say()
    say(f"The full output is in {screen_log}")
    sys.exit(process.returncode or 1)

counts = {}
for row in summary.read_text().splitlines():
    key, _, value = row.partition(": ")
    if value.isdigit():
        counts[key] = int(value)

say()
say(f"Finished in {(time.time() - start) / 60:.1f} minutes.")
say()
say("Quick checks")
if counts.get("rRNA", 0):
    say(f"  OK     rRNA genes found: {counts['rRNA']}")
elif contigs > 20:
    say("  LOOK   No rRNA genes. This genome is in many pieces, and rRNA genes are")
    say("         often lost when a genome is assembled. The organism has them.")
else:
    say("  LOOK   No rRNA genes. Every bacterium has them, so something may have")
    say("         failed. See 'Known issue' in README.md")
density = 1000 * counts.get("CDS", 0) / max(counts.get("bases", 1), 1)
if 0.7 <= density <= 1.3:
    say(f"  OK     Protein genes found: {counts.get('CDS', 0):,}, about one per 1,000 bases")
else:
    say(f"  LOOK   Protein genes found: {counts.get('CDS', 0):,}. Bacteria usually have")
    say("         about one per 1,000 bases.")
say()
say(f"Your results: {outdir / (name + '.tsv')}")
say("Open it and look up a gene you know.")
say(f"All the technical details: {screen_log}")
