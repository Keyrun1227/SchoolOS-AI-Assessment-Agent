export type Role = "principal" | "teacher" | "student" | "parent" | "school_admin";
export type Student = { id:number; code:string; name:string; section:string; math:number|null; science:number|null; english:number|null; attendance:number; status:string };
export type Assessment = { id:number; title:string; class_name:string; subject:string; date:string; max_marks:number; average:number|null; result_count:number; status:string };
export type Dashboard = { school_name:string; role:Role; metrics:{students:number;assessments:number;support:number;attendance:number}; students:Student[]; assessments:Assessment[]; topic_performance:{topic:string;percentage:number}[]; tasks:{id:number;title:string;status:string;due_date:string}[]; message:string };
const API = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
export async function getDashboard(role:Role):Promise<Dashboard>{
  const r=await fetch(`${API}/api/dashboard?role=${role}`,{cache:"no-store"});
  if(!r.ok) throw new Error(`API returned ${r.status}`);
  return r.json();
}
export async function saveMarks(resultId:number, marks:{question_id:number;marks_awarded:number}[]){
  const r=await fetch(`${API}/api/marks/${resultId}`,{method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify({marks})});
  const body=await r.json().catch(()=>({}));
  if(!r.ok) throw new Error(body.detail || `Could not save marks (${r.status})`);
  return body;
}
export async function getAssessments(){
  const r=await fetch(`${API}/api/assessments`,{cache:"no-store"});
  if(!r.ok) throw new Error(`API returned ${r.status}`);
  return r.json();
}
