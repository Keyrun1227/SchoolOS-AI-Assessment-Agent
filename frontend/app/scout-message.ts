const SCOUT_SAFE_FALLBACK = "I'm having trouble processing that response. Please try again.";
const SCOUT_INTERNAL_MARKERS = /(?:^|\n)\s*(?:previous[- ]turn|user message|context|intent|constraints|draft message|json format|verified product knowledge|thought|analysis|reasoning|system prompt|developer instructions|internal notes|goal)\s*:/i;
export function isSafeScoutText(value:string):boolean{
 const text=value.trim();
 if(!text||text.length>1200||SCOUT_INTERNAL_MARKERS.test(text))return false;
 if(/return only json|keys?\s*[`'"]?message[`'"]?\s*[,/]|\braw json\b|\bhidden reasoning\b|\bprevious-turn summary\b/i.test(text))return false;
 if(/^```|^\s*\{\s*["']message["']\s*:/i.test(text))return false;
 return true;
}
export function cleanScoutMessage(raw:string){
 const text=(raw||"").trim();
 if(!text)return SCOUT_SAFE_FALLBACK;
 // Accept a structured response only by extracting its validated user-facing message field.
 const candidates=[text.replace(/^```(?:json)?\s*/i,"").replace(/\s*```$/,""),...(text.match(/\{[\s\S]*\}/g)||[])];
 for(const candidate of candidates){
  try{
   const parsed=JSON.parse(candidate);
   if(parsed&&typeof parsed.message==="string"&&isSafeScoutText(parsed.message))return parsed.message.trim();
  }catch{}
 }
 // Plain text is allowed only when it looks like a normal answer, never internal prompt material.
 return isSafeScoutText(text)?text:SCOUT_SAFE_FALLBACK;
}
