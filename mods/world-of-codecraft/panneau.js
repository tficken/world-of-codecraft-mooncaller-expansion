// The notice board overlay (role "panneau"), opened by clicking the board in the village.
// Live districts first (banner, path, state gem, hero count; click: go there), then the
// recently closed ones read from Herdr's view.json ("recent") as quick links — click one
// and the district reopens at its path with a Kimi hero (space.new + argv ["kimi"]).
// Esc or an outside click closes the overlay.

import { div } from "gpui-kit";
import { h_flex, v_flex } from "gpui-base";
import { spaces, agents, run, props, closeOverlay, readTextFile, appHome } from "herdr";
import { district, clip, folder } from "./kit.js";
import { t } from "./i18n.js";
import { P, frame, frameT, bar, pic, txt, title, gem, banner } from "./ui.js";

const norm = (p) => String(p ?? "").replace(/[\\/]+$/, "").toLowerCase();
const tail = (p) => String(p ?? "").split(/[\\/]/).filter(Boolean).pop() ?? "";

export default class Panneau {
  init(_pr, cx) {
    this.recent = [];
    cx.spawn(async (cx) => {
      try {
        const v = JSON.parse(await readTextFile(`${appHome()}/view.json`));
        this.recent = (Array.isArray(v.recent) ? v.recent : []).filter((r) => r && r.folder);
      } catch {
        this.recent = [];
      }
      cx.notify();
    });
  }

  row(sp, heroes) {
    const d = district(sp);
    const st = sp.status;
    const on = sp.active;
    const path = folder(sp.folder) || "—";
    return h_flex().id(`pann-${sp.id}`).relative().flex_none().min_h(44).pl(4).pr(8).py(4).gap(8).items_center().rounded(2).cursor_pointer()
      .bg(on ? "#e8d9b0" : "#00000000").hover((s) => s.bg(on ? "#e8d9b0" : "#ffffff10"))
      .tooltip(`${path} ${t("boardGo")}`)
      .on_mouse_down("left", (_e, cx) => cx.stop_propagation())
      .on_click(() => { closeOverlay(props()?.overlay); run("space.select", { id: sp.id }); })
      .child(div().flex_none().mt(-4).child(banner(d)))
      .child(v_flex().flex_1().min_w(0).gap(0)
        .child(txt(`${d.num} · ${clip(d.nom, 24)}${sp.machine ? ` @${sp.machine}` : ""}`, 16, on ? P.ink2 : P.cream, 800).truncate())
        .child(txt(clip(path, 44), 13, on ? P.inkSoft : P.muted, 700).truncate()))
      .when(Boolean(st), (e) => e.child(div().flex_none().child(gem(st, true))))
      .child(txt(t("heroes", heroes.length), 13, on ? P.inkSoft : P.dim, 700).flex_none());
  }

  link(r) {
    const name = r.name || tail(r.folder) || r.folder;
    const path = folder(r.folder);
    return h_flex().id(`pann-r-${norm(r.folder).replace(/[^a-z0-9]/g, "")}`).relative().flex_none().min_h(40).pl(4).pr(8).py(4).gap(8).items_center().rounded(2).cursor_pointer()
      .hover((s) => s.bg("#ffffff10"))
      .tooltip(`${path} ${t("boardReopen")}`)
      .on_mouse_down("left", (_e, cx) => cx.stop_propagation())
      .on_click(() => { closeOverlay(props()?.overlay); run("space.new", { name: r.name || "", folder: r.folder, argv: ["kimi"] }); })
      .child(div().w(20).flex_none().flex().justify_center().child(pic("ic-plus", 11, 11)))
      .child(v_flex().flex_1().min_w(0).gap(0)
        .child(txt(clip(name, 30), 16, P.muted, 800).truncate())
        .child(txt(clip(path, 44), 13, P.dim, 700).truncate()));
  }

  render(_cx) {
    const all = agents();
    const list = spaces();
    const liveFolders = new Set(list.map((sp) => norm(sp.folder)));
    const liveNames = new Set(list.map((sp) => norm(sp.name)).filter(Boolean));
    // A quick link is redundant only when the same district is live again: match a named
    // link by name, an unnamed one by folder.
    const recent = (this.recent ?? []).filter((r) =>
      r.name ? !liveNames.has(norm(r.name)) : !liveFolders.has(norm(r.folder)));
    const rows = list.map((sp) => this.row(sp, all.filter((a) => a.space === sp.id)));
    if (recent.length) {
      rows.push(div().flex_none().px(4).pt(6).pb(1).child(txt(t("boardRecent"), 12, P.dim, 800)));
      rows.push(...recent.map((r) => this.link(r)));
    }
    const T = frameT("cadre");
    return div().id("panneau").size_full().relative().bg(P.leather)
      .child(v_flex().absolute().left(T).right(T).top(T).bottom(T).p(4)
        .child(div().relative().flex_none().h(30).children(bar("bandeau"))
          .child(h_flex().absolute().left(24).right(24).top(0).bottom(0).gap(8).items_center()
            .child(title(t("boardTitle"), 17, P.goldHi).flex_1())
            .child(txt(t("boardSub"), 13, P.muted))))
        .child(v_flex().id("pann-list").flex_1().min_h(0).overflow_y_scrollbar().px(2).pt(4).gap(1)
          .children(rows.length ? rows : [div().p(8).child(txt(t("boardEmpty"), 14, P.muted))])))
      .children(frame("cadre"));
  }
}
