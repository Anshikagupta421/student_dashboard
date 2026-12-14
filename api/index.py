from __future__ import annotations

from pathlib import Path

import pandas as pd
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed"

PERFORMANCE = pd.read_csv(DATA_DIR / "student_performance_summary.csv")
MARKS = pd.read_csv(DATA_DIR / "marks_clean.csv")

app = FastAPI(title="Student Performance Dashboard")


def filtered_performance(
    classes: str | None,
    genders: str | None,
    grades: str | None,
    search: str | None,
) -> pd.DataFrame:
    frame = PERFORMANCE.copy()

    if classes:
        frame = frame[frame["class_name"].isin([value.strip() for value in classes.split(",") if value.strip()])]
    if genders:
        frame = frame[frame["gender"].isin([value.strip() for value in genders.split(",") if value.strip()])]
    if grades:
        frame = frame[frame["grade"].isin([value.strip() for value in grades.split(",") if value.strip()])]
    if search:
        query = search.strip().lower()
        frame = frame[
            frame["student_name"].str.lower().str.contains(query, na=False)
            | frame["student_id"].str.lower().str.contains(query, na=False)
        ]

    return frame


@app.get("/api/stats")
def get_stats(
    classes: str | None = Query(default=None),
    genders: str | None = Query(default=None),
    grades: str | None = Query(default=None),
    search: str | None = Query(default=None),
) -> dict:
    frame = filtered_performance(classes, genders, grades, search)
    if frame.empty:
        return {
            "totalStudents": 0,
            "averageMarks": 0,
            "averageAttendance": 0,
            "passPercentage": 0,
            "lowAttendance": 0,
        }
    return {
        "totalStudents": int(len(frame)),
        "averageMarks": round(float(frame["overall_percentage"].mean()), 2),
        "averageAttendance": round(float(frame["attendance_percentage"].mean()), 2),
        "passPercentage": round(float((frame["pass_fail_status"] == "Pass").mean() * 100), 2),
        "lowAttendance": int(frame["is_low_attendance"].sum()),
    }


@app.get("/api/students")
def get_students(
    classes: str | None = Query(default=None),
    genders: str | None = Query(default=None),
    grades: str | None = Query(default=None),
    search: str | None = Query(default=None),
) -> list[dict]:
    frame = filtered_performance(classes, genders, grades, search)
    columns = [
        "student_rank",
        "student_id",
        "student_name",
        "class_name",
        "gender",
        "overall_percentage",
        "attendance_percentage",
        "grade",
        "pass_fail_status",
        "failed_subjects",
        "attendance_status",
    ]
    return frame.sort_values(["student_rank", "student_id"])[columns].fillna("").to_dict("records")


@app.get("/api/options")
def get_options() -> dict:
    return {
        "classes": sorted(PERFORMANCE["class_name"].dropna().unique().tolist()),
        "genders": sorted(PERFORMANCE["gender"].dropna().unique().tolist()),
        "grades": ["O", "A+", "A", "B+", "B", "C", "F"],
    }


@app.get("/", response_class=HTMLResponse)
def dashboard() -> HTMLResponse:
    return HTMLResponse(
        content="""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Student Performance Dashboard</title>
  <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
  <style>
    :root { --navy:#1e3a5f; --blue:#2e86ab; --green:#2a9d8f; --red:#e76f51; --ink:#1e293b; --line:#e2e8f0; }
    * { box-sizing:border-box; }
    body { margin:0; background:#f8fafc; color:var(--ink); font-family:Segoe UI,Arial,sans-serif; }
    .shell { max-width:1500px; margin:auto; padding:24px; }
    .header { background:linear-gradient(135deg,var(--navy),var(--blue)); color:white; border-radius:14px; padding:22px 26px; }
    .header h1 { margin:0 0 6px; font-size:27px; } .header p { margin:0; opacity:.9; }
    .controls { display:grid; grid-template-columns:repeat(4,minmax(150px,1fr)) 1.5fr; gap:12px; margin:18px 0; }
    label { display:flex; flex-direction:column; gap:6px; font-size:13px; font-weight:700; }
    select,input { height:42px; border:1px solid var(--line); border-radius:8px; background:white; padding:8px 10px; }
    .cards { display:grid; grid-template-columns:repeat(5,1fr); gap:12px; margin-bottom:16px; }
    .card { background:white; border:1px solid var(--line); border-top:4px solid var(--blue); border-radius:10px; padding:16px; text-align:center; }
    .card .value { font-size:27px; font-weight:800; color:var(--navy); } .card .label { color:#64748b; font-size:12px; text-transform:uppercase; margin-top:5px; }
    .grid { display:grid; grid-template-columns:1.1fr .9fr; gap:16px; } .panel { background:white; border:1px solid var(--line); border-radius:10px; padding:12px; min-height:420px; }
    .table-panel { grid-column:1 / -1; overflow:auto; } table { width:100%; border-collapse:collapse; font-size:13px; } th,td { padding:10px; border-bottom:1px solid var(--line); text-align:left; } th { background:#f1f5f9; position:sticky; top:0; }
    @media(max-width:900px) { .controls,.cards,.grid { grid-template-columns:1fr 1fr; } .table-panel { grid-column:auto; } }
  </style>
</head>
<body>
  <main class="shell">
    <div class="header"><h1>Student Performance &amp; Attendance Dashboard</h1><p>Interactive College Analytics Portal</p></div>
    <div class="controls">
      <label>Class<select id="classFilter" multiple></select></label>
      <label>Gender<select id="genderFilter" multiple></select></label>
      <label>Grade<select id="gradeFilter" multiple></select></label>
      <label>Search<input id="searchFilter" placeholder="Name or Student ID"></label>
    </div>
    <div class="cards">
      <div class="card"><div class="value" id="total">-</div><div class="label">Total Students</div></div>
      <div class="card"><div class="value" id="marks">-</div><div class="label">Average Marks</div></div>
      <div class="card"><div class="value" id="attendance">-</div><div class="label">Average Attendance</div></div>
      <div class="card"><div class="value" id="pass">-</div><div class="label">Pass Percentage</div></div>
      <div class="card"><div class="value" id="low">-</div><div class="label">Low Attendance</div></div>
    </div>
    <div class="grid">
      <div class="panel" id="topChart"></div>
      <div class="panel" id="gradeChart"></div>
      <div class="panel table-panel"><table><thead><tr><th>Rank</th><th>ID</th><th>Name</th><th>Class</th><th>Marks</th><th>Attendance</th><th>Grade</th><th>Status</th></tr></thead><tbody id="tableBody"></tbody></table></div>
    </div>
  </main>
<script>
const params = () => {
  const selected = id => Array.from(document.querySelector(id).selectedOptions).map(o => o.value).join(',');
  const p = new URLSearchParams();
  const c = selected('#classFilter'), g = selected('#genderFilter'), r = selected('#gradeFilter');
  if(c) p.set('classes', c); if(g) p.set('genders', g); if(r) p.set('grades', r);
  if(document.querySelector('#searchFilter').value.trim()) p.set('search', document.querySelector('#searchFilter').value.trim());
  return p;
};
async function loadOptions() {
  const d = await fetch('/api/options').then(r => r.json());
  for (const [id,key] of [['classFilter','classes'],['genderFilter','genders'],['gradeFilter','grades']]) {
    const select = document.querySelector('#'+id);
    d[key].forEach(v => { const o=document.createElement('option'); o.value=v; o.textContent=v; select.appendChild(o); });
  }
  load();
}
async function load() {
  const p=params(), qs=p.toString();
  const [stats,students] = await Promise.all([fetch('/api/stats?'+qs).then(r=>r.json()),fetch('/api/students?'+qs).then(r=>r.json())]);
  document.querySelector('#total').textContent=stats.totalStudents;
  document.querySelector('#marks').textContent=stats.averageMarks+'%';
  document.querySelector('#attendance').textContent=stats.averageAttendance+'%';
  document.querySelector('#pass').textContent=stats.passPercentage+'%';
  document.querySelector('#low').textContent=stats.lowAttendance;
  const top=[...students].sort((a,b)=>b.overall_percentage-a.overall_percentage).slice(0,10).reverse();
  Plotly.newPlot('topChart',[{type:'bar',orientation:'h',x:top.map(s=>s.overall_percentage),y:top.map(s=>s.student_name),marker:{color:'#2e86ab'},text:top.map(s=>s.overall_percentage+'%'),textposition:'outside'}],{title:'Top 10 Students',margin:{l:130,r:30,t:50,b:40},paper_bgcolor:'white',plot_bgcolor:'white',font:{family:'Segoe UI'}},{responsive:true});
  const grades={}; students.forEach(s=>grades[s.grade]=(grades[s.grade]||0)+1);
  Plotly.newPlot('gradeChart',[{type:'pie',labels:Object.keys(grades),values:Object.values(grades),hole:.5}],{title:'Grade Distribution',margin:{l:20,r:20,t:50,b:20},paper_bgcolor:'white'},{responsive:true});
  document.querySelector('#tableBody').innerHTML=students.map(s=>`<tr><td>${s.student_rank}</td><td>${s.student_id}</td><td>${s.student_name}</td><td>${s.class_name}</td><td>${s.overall_percentage}%</td><td>${s.attendance_percentage}%</td><td>${s.grade}</td><td>${s.pass_fail_status}</td></tr>`).join('');
}
document.querySelectorAll('select').forEach(e=>e.addEventListener('change',load));
document.querySelector('#searchFilter').addEventListener('input',()=>{clearTimeout(window.t);window.t=setTimeout(load,300)});
loadOptions();
</script>
</body>
</html>"""
    )
