/** Pure helpers for the SchoolOS three-mission demo game. */
export type MissionRun = { order: number[]; step: number; completed: number[] };

export function createMissionOrder(previous: number[] = [], random: () => number = Math.random): number[] {
  const order = [0, 1, 2];
  for (let i = order.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [order[i], order[j]] = [order[j], order[i]];
  }
  if (previous.length && order[0] === previous[0]) {
    const swap = order.findIndex((value, index) => index > 0 && value !== previous[0]);
    if (swap > 0) [order[0], order[swap]] = [order[swap], order[0]];
  }
  return order;
}

/** Each mission position can be awarded once, regardless of repeated events. */
export function awardMission(completed: number[], missionPosition: number): number[] {
  if (!Number.isInteger(missionPosition) || missionPosition < 0 || missionPosition > 2) return [...completed];
  return completed.includes(missionPosition) ? [...completed] : [...completed, missionPosition].sort((a, b) => a - b);
}

export function missionScore(completed: number[]): number {
  return new Set(completed.filter(n => Number.isInteger(n) && n >= 0 && n <= 2)).size * 100;
}

export function missionRunComplete(completed: number[]): boolean {
  return new Set(completed.filter(n => Number.isInteger(n) && n >= 0 && n <= 2)).size === 3;
}

/** Advance one validated decision; mission awards occur only at steps 4, 8 and 12. */
export function advanceDecisionStep(step: number, answerCorrect: boolean): { nextStep: number; completedMissionPosition: number | null; complete: boolean } | null {
  if (!answerCorrect || !Number.isInteger(step) || step < 0 || step > 11) return null;
  const nextStep = step + 1;
  const completedMissionPosition = nextStep % 4 === 0 ? Math.floor(step / 4) : null;
  return { nextStep, completedMissionPosition, complete: nextStep === 12 };
}
