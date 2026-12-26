// The Fields of Load: the barn's plowed rows grow wheat with the machine's load
// (CPU, memory, disk C:), sampled locally every 30 s. The scarecrow slumps when
// the processor is overworked and hops for help past 90%. Purely local — no network.

import { div, svg } from "gpui-kit";
import { exec } from "herdr";
import { t } from "./i18n.js";

const ART = "mods/world-of-codecraft/art";
const X0 = 24, STEP = 34, N = 8;
const SCARE_X = 245; // clear of the fence cut-outs (they draw over the field)
const ROWS = [
  { key: "cpu", y: 302 },
  { key: "ram", y: 336 },
  { key: "disk", y: 370 },
];
export const DEMO_LOAD = { cpu: 42, ram: 61, disk: 78 };

const wheatColor = (pct) => (pct >= 90 ? "#8a5a2e" : pct >= 70 ? "#c9a227" : "#8fae3e");
const jit = (i, row) => ((i * 7 + row * 13) % 5) - 2;

/** CPU, memory and disk C: use as percents, or null when the sample fails. */
export async function sampleLoad() {
  try {
    const ps = "$c=(Get-CimInstance Win32_Processor | Measure-Object LoadPercentage -Average).Average;" +
      "$o=Get-CimInstance Win32_OperatingSystem;$d=Get-CimInstance Win32_LogicalDisk -Filter \"DeviceID='C:'\";" +
      "@{cpu=[int]$c;ram=[int](100*($o.TotalVisibleMemorySize-$o.FreePhysicalMemory)/$o.TotalVisibleMemorySize);" +
      "disk=[int](100*($d.Size-$d.FreeSpace)/$d.Size)}|ConvertTo-Json -Compress";
    const r = await exec("pwsh", ["-NoProfile", "-Command", ps], { timeout: 20_000 });
    const v = JSON.parse(r.stdout);
    return typeof v?.cpu === "number" ? v : null;
  } catch {
    return null;
  }
}

/** The wheat rows, the scarecrow and the tooltip hit area, for the world layer. */
export function fields(load, night) {
  const pct = { cpu: load?.cpu ?? 30, ram: load?.ram ?? 45, disk: load?.disk ?? 60 };
  const els = [div().absolute().left(0).top(281).w(310).h(119).tooltip(t("fieldsTip", pct.cpu, pct.ram, pct.disk))];
  for (let r = 0; r < ROWS.length; r++) {
    const { key, y } = ROWS[r];
    for (let i = 0; i < N; i++) {
      const h = Math.max(6, Math.round((pct[key] / 100) * 24 + jit(i, r)));
      const w = Math.round((h * 11) / 16);
      els.push(svg(`${ART}/ble.svg`).absolute().left(X0 + i * STEP - Math.round(w / 2)).top(y - h)
        .w(w).h(h).text_color(wheatColor(pct[key])));
    }
  }
  const tired = pct.cpu >= 50, frantic = pct.cpu >= 90;
  let crow = svg(`${ART}/epouvantail${tired ? "-las" : ""}.svg`).absolute().left(SCARE_X).top(frantic ? 290 : 292)
    .w(16).h(24).text_color(night ? "#6b5a44" : "#5a4632").tooltip(t("crowTip"));
  if (frantic) crow = crow.loop("top", { from: 292, to: 287, period: 380 });
  els.push(crow);
  return els;
}
