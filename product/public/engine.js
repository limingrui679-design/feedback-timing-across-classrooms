export const VERSION = 1;
export const EXPOSURE_MS = 60_000;
export const NUMERIC_TOLERANCE_PP = 0.0500001;
const total = (values) => values.reduce((a, b) => a + b, 0);

export function rates(item) {
  if (
    item.groups.length !== 2 ||
    item.cells.length !== 2 ||
    !item.strata.length
  )
    throw new Error("Expected two comparison groups");
  const byGroup = item.cells.map((row) => {
    if (row.length !== item.strata.length)
      throw new Error("Stratum count mismatch");
    row.forEach(([s, n]) => {
      if (
        !Number.isInteger(n) ||
        !Number.isInteger(s) ||
        n <= 0 ||
        s < 0 ||
        s > n
      )
        throw new Error("Invalid cell count");
    });
    const n = total(row.map((c) => c[1]));
    return {
      n,
      crude: total(row.map((c) => c[0])) / n,
      within: row.map(([s, d]) => s / d),
      mix: row.map((c) => c[1] / n),
    };
  });
  const grand = total(byGroup.map((g) => g.n));
  const common = item.strata.map(
    (_, i) => total(item.cells.map((row) => row[i][1])) / grand,
  );
  return { byGroup, common };
}

export function standard(within, weights) {
  if (
    within.length !== weights.length ||
    weights.some((w) => !Number.isFinite(w) || w < 0) ||
    Math.abs(total(weights) - 1) > 1e-10
  )
    throw new Error("Weights must form a shared probability distribution");
  return total(within.map((v, i) => v * weights[i]));
}

export function key(item) {
  const { byGroup } = rates(item);
  const adjusted = byGroup.map((g) =>
    standard(
      g.within,
      item.strata.map(() => 1 / item.strata.length),
    ),
  );
  const winner = (a, b) => (a === b ? "tie" : item.groups[a > b ? 0 : 1]);
  return {
    raw: winner(byGroup[0].crude, byGroup[1].crude),
    adjusted: winner(...adjusted),
    percentages: adjusted.map((p) => 100 * p),
  };
}

export function evaluate(item, response) {
  const answer = key(item);
  const parts = {
    crude: response.raw === answer.raw,
    standardized: response.adjusted === answer.adjusted,
    firstRate:
      Math.abs(response.percentages[0] - answer.percentages[0]) <=
      NUMERIC_TOLERANCE_PP,
    secondRate:
      Math.abs(response.percentages[1] - answer.percentages[1]) <=
      NUMERIC_TOLERANCE_PP,
  };
  return {
    earned: Object.values(parts).filter(Boolean).length,
    possible: 4,
    parts,
  };
}

export function createAttempt(bytes, { timed, now, id }) {
  if (bytes.length < 4)
    throw new Error("Four independent assignment bits required");
  return {
    version: VERSION,
    id,
    started: now,
    timed,
    arm: bytes[0] & 1 ? "counterexample" : "worked",
    order: bytes[1] & 1 ? ["west", "east"] : ["east", "west"],
    flipped: { east: Boolean(bytes[2] & 1), west: Boolean(bytes[3] & 1) },
    stage: "diagnostic",
    diagnostic: null,
    activeMs: 0,
    responses: [],
    finished: null,
  };
}

export function oriented(item, flipped) {
  return flipped
    ? {
        ...item,
        groups: [...item.groups].reverse(),
        cells: [...item.cells].reverse(),
        excluded: [...item.excluded].reverse(),
      }
    : item;
}

export function submitDiagnostic(state, answer, now) {
  if (
    state.stage !== "diagnostic" ||
    !["supports", "insufficient", "opposite"].includes(answer.choice) ||
    !answer.reason.trim()
  )
    throw new Error("Choose a conclusion and record your reason.");
  return {
    ...state,
    diagnostic: { ...answer, reason: answer.reason.trim(), at: now },
    stage: "feedback",
  };
}

export function advanceClock(state, elapsed) {
  if (state.stage !== "feedback" || !Number.isFinite(elapsed) || elapsed < 0)
    return state;
  const activeMs = state.timed
    ? Math.min(EXPOSURE_MS, state.activeMs + elapsed)
    : state.activeMs + elapsed;
  return {
    ...state,
    activeMs,
    stage: state.timed && activeMs === EXPOSURE_MS ? "transfer" : "feedback",
  };
}

export function finishUntimed(state) {
  if (state.stage !== "feedback" || state.timed)
    throw new Error("Cannot skip this exposure");
  return { ...state, stage: "transfer" };
}

export function submitTransfer(state, item, answer, now) {
  if (
    state.stage !== "transfer" ||
    state.order[state.responses.length] !== item.id
  )
    throw new Error(
      "This attempt has already been recorded or is out of sequence",
    );
  if (
    ![answer.raw, answer.adjusted].every((g) =>
      [...item.groups, "tie"].includes(g),
    ) ||
    !Array.isArray(answer.percentages) ||
    answer.percentages.length !== 2 ||
    !answer.percentages.every(
      (v) => typeof v === "number" && Number.isFinite(v) && v >= 0 && v <= 100,
    ) ||
    !answer.reason?.trim()
  )
    throw new Error(
      "Enter both rates, both conclusions, and a short explanation.",
    );
  const responses = [
    ...state.responses,
    {
      caseId: item.id,
      groupOrder: [...item.groups],
      ...answer,
      reason: answer.reason.trim(),
      at: now,
    },
  ];
  return {
    ...state,
    responses,
    stage: responses.length === state.order.length ? "complete" : "transfer",
    finished: responses.length === state.order.length ? now : null,
  };
}
