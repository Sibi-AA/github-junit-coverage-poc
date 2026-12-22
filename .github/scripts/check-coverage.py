import os, sys, re, subprocess, xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path

def limit(name):
    value = Decimal(os.environ.get(name, ''))
    if not value.is_finite() or not 0 <= value <= 100:
        raise ValueError(name + ' must be between 0 and 100')
    return value

def ratio(covered, missed):
    return Decimal(100)*covered/(covered+missed) if covered+missed else None

def main():
    try:
        overall_min, changed_min = limit('MIN_JUNIT_COVERAGE'), limit('MIN_CHANGED_LINE_COVERAGE')
        base, head = os.environ['PR_BASE_SHA'], os.environ['PR_MERGE_SHA']
        if not all(re.fullmatch('[0-9a-fA-F]{40}', s) for s in (base,head)):
            raise ValueError('Invalid PR commit identifiers')
        root = ET.parse('target/site/jacoco/jacoco.xml').getroot()
        totals = {}
        for c in root.findall('counter'):
            totals[c.get('type')] = ratio(int(c.get('covered')),int(c.get('missed')))
        overall = totals.get('LINE')
        if overall is None: raise ValueError('No overall line coverage')
        sources = {}
        for pkg in root.findall('package'):
            for src in pkg.findall('sourcefile'):
                path = 'src/main/java/' + pkg.get('name') + '/' + src.get('name')
                sources[path] = {int(line.get('nr')): int(line.get('ci')) > 0 for line in src.findall('line')}
        diff = subprocess.run(['git','diff','--no-ext-diff','--no-renames','--unified=0','--diff-filter=ACM',base+'..'+head,'--','src/main/java/'],check=True,capture_output=True,text=True).stdout
        changed = {}; path = None
        for text in diff.splitlines():
            if text.startswith('+++ '):
                path = text[6:] if text.startswith('+++ b/src/main/java/') and text.endswith('.java') else None
            elif path and text.startswith('@@ '):
                match = re.search(r'\+(\d+)(?:,(\d+))?\s',text)
                if not match: raise ValueError('Unrecognized diff hunk')
                start = int(match.group(1)); count = int(match.group(2) or 1)
                changed.setdefault(path,set()).update(range(start,start+count))
        touched = []
        for path, numbers in changed.items():
            if path not in sources: raise ValueError('Changed Java file missing from report: '+path)
            touched.extend((path,n,sources[path][n]) for n in sorted(numbers) if n in sources[path])
        covered = sum(hit for _,_,hit in touched)
        changed_pct = ratio(covered,len(touched)-covered)
        good_overall = overall >= overall_min
        good_changed = changed_pct is None or changed_pct >= changed_min
        fmt = lambda n: 'N/A' if n is None else f'{n:.2f}%'
        lines = ['## JUnit Coverage Report','','| Metric | Actual | Required | Result |','|---|---:|---:|---|',f'| Overall core line coverage | {fmt(overall)} | {overall_min}% | {"PASS" if good_overall else "FAIL"} |',f'| Changed executable Java lines | {fmt(changed_pct)} ({covered}/{len(touched)}) | {changed_min}% | {"N/A" if changed_pct is None else "PASS" if good_changed else "FAIL"} |',f'| Instruction coverage | {fmt(totals.get("INSTRUCTION"))} | Informational | |',f'| Branch coverage | {fmt(totals.get("BRANCH"))} | Informational | |','',f'**Final result: {"PASS" if good_overall and good_changed else "FAIL"}**']
        uncovered = [(p,n) for p,n,hit in touched if not hit]
        if uncovered: lines += ['','### Uncovered changed lines'] + [f'- `{p}:{n}`' for p,n in uncovered[:30]]
        summary = '\n'.join(lines)+'\n'
        print(summary)
        if os.environ.get('GITHUB_STEP_SUMMARY'):
            with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf-8') as f: f.write(summary)
        return 0 if good_overall and good_changed else 1
    except Exception as error:
        message = 'Coverage validation FAILED: '+str(error)
        print(message,file=sys.stderr)
        if os.environ.get('GITHUB_STEP_SUMMARY'):
            with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf-8') as f: f.write('## JUnit Coverage Report\n\n'+message+'\n')
        return 1

if __name__ == '__main__': sys.exit(main())
