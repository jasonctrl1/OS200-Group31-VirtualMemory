# Module 2 (page replacement): five small commits

Read this first: whoever owns Module 2 should make these commits from their OWN GitHub account. If that is
one of your teammates, give them this folder. If your group agreed that you take Module 2 as well, list that
in Group31_members.txt. Either way, read each patch (open the .patch file) before you apply it, make sure you
can explain it, and mention in the report's AI usage section that these changes were drafted with AI help.

Keep this folder OUTSIDE the repo folder (e.g. next to it) so it is not committed.

From inside your cloned repo, on your own branch:

    git checkout -b feature/replacement

Step 1: edge-case tests (more frames than pages, one frame, Optimal is a lower bound, LFU eviction)

    git apply ../module2_steps/step1_tests.patch
    python -m unittest discover -s tests -v
    git add -A
    git commit -m "add edge-case tests for replacement algorithms"
    git push -u origin feature/replacement

Step 2: cumulative faults chart and its test

    git apply ../module2_steps/step2_timeline_chart.patch
    python -m unittest discover -s tests -v
    git add -A
    git commit -m "add cumulative page faults timeline chart"
    git push

Step 3: command line saves the timeline chart

    git apply ../module2_steps/step3_cli_saves_timeline.patch
    python main.py data/classic.json --save-charts
    git add -A
    git commit -m "save faults timeline chart from the command line"
    git push

Step 4: input file where LFU does badly, plus a test

    git apply ../module2_steps/step4_lfu_demo_input.patch
    python main.py data/lfu_weakness.json --frames 3
    git add -A
    git commit -m "add LFU weakness demo input and test"
    git push

Step 5: README section for Module 2

    git apply ../module2_steps/step5_readme_module2.patch
    git add -A
    git commit -m "document module 2 in the README"
    git push

Then open a pull request on GitHub (feature/replacement into main) and ask a teammate to review it.

Spread the steps over different days if you can: the brief counts commits per person over at least 3
different weeks, and 5 commits is only part of the 10 each member needs. Add your own commits too (your
Owner line, your report section, small fixes you find).

Do not run `git commit --amend` or change the dates of commits.
