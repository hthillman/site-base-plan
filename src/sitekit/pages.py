"""Server-rendered HTML for the public site: tool, about, sources, privacy."""

from __future__ import annotations

import importlib.util
import json
import os
from html import escape
from pathlib import Path

from .config import NO_BOUNDARY_STATES
from .config import DISCLAIMER
from .geocode import STATES
from .plugins import testfit_available

SAMPLES = Path(__file__).resolve().parent / "data" / "samples.json"
TIP_URL = os.environ.get("TIP_URL", "")  # optional tip / donation link shown after a run and in the footer


def _allowances() -> tuple[int, int]:
    """(no-account, free-account) plans a month; (0, 0) while monthly limits are off."""
    def n(k: str) -> int:
        try:
            return int(os.environ.get(k, "0") or 0)
        except ValueError:
            return 0
    from .web import free_allowance

    return n("ANON_PLANS_PER_MONTH"), free_allowance()


def allowance_line() -> str:
    """The homepage line under the lede: the free allowance while limits are on, else the original wording."""
    anon, acct = _allowances()
    if not acct:
        return "<span>Free for everyday use</span> · <span>No account needed</span> · <span>Not a survey</span>"
    first = f"<span>{anon} free plans a month</span> · <span>{acct} with a free account</span>" if anon else f"<span>{acct} free plans a month</span>"
    return f"{first} · <span>Not a survey</span>"


def allowance_li() -> str:
    anon, acct = _allowances()
    if not acct:
        return ""
    return f"<li>{anon} plans a month without an account, {acct} with a free account (no password).</li>\n" if anon else f"<li>{acct} plans a month with a free account.</li>\n"


def tip_url() -> str:
    """The tip link, until Pro is on sale: then the site asks for Pro instead of tips."""
    return "" if pro_live() else TIP_URL
CONTACT_EMAIL = os.environ.get("CONTACT_EMAIL", "")  # hosted site only; kept out of the open-source code
TERMS_ON = importlib.util.find_spec("sitekit.terms") is not None and importlib.import_module("sitekit.terms").READY
TERMS_LINK = ' · <a href="/terms">Terms</a>' if TERMS_ON else ""
TERMS_VERSION = importlib.import_module("sitekit.terms").TERMS_VERSION if TERMS_ON else ""
GATE_VERSION = f"{TERMS_VERSION}.2" if TERMS_ON else ""  # bump to show the first-build checkbox again after its wording changes
TERMS_GATE_TEXT = 'Basesheet does not provide professional advice, and its maps are not surveys or certified site plans. Verify important information with surveyors and your jurisdiction before you rely on it for design, permitting, purchase, financing, construction or any other decision. (<a href="/terms" target="_blank">Terms</a>)'
CONTACT_HTML = f'<a href="mailto:{escape(CONTACT_EMAIL)}">{escape(CONTACT_EMAIL)}</a>' if CONTACT_EMAIL else ""
def firms_link() -> str:
    """Footer link for firms: Basesheet Pro once it's on sale, the early-access page before that."""
    if pro_live():
        return '<a href="/pricing" data-ev="firms_click">Basesheet Pro</a>'
    on = os.environ.get("FIRMS_PAGE", "") not in ("", "0", "false")
    return '<a href="/firms" data-ev="firms_click">Using this at a firm?</a>' if on else ""

CSS = """
:root{--bg:#fbfaf7;--ink:#1c1c1a;--muted:#6a6963;--faint:#9a988f;--line:#e4e1d8;--field:#fff;--accent:#2f5d50;--accent-ink:#fff;
--alert:#b3261e;--caution:#9a5800;--missing:#6a1b9a;--info:#4a5a62}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--ink:#ebeae4;--muted:#a3a19a;--faint:#76746d;--line:#2e2d29;--field:#1c1c1a;
--accent:#86c0ab;--accent-ink:#0f1f19;--alert:#f08a84;--caution:#e8a64c;--missing:#c9a0e6;--info:#a7b8c0}}
[hidden]{display:none!important}*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif}
a{color:var(--accent);text-underline-offset:2px}
.wrap{max-width:720px;margin:0 auto;padding:0 16px}
header .wrap{display:flex;align-items:baseline;gap:20px;padding-top:22px;padding-bottom:6px;flex-wrap:wrap}
.brand{font-weight:650;color:var(--ink);text-decoration:none;letter-spacing:-.01em;margin-right:auto;display:inline-flex;align-items:center;gap:8px}.brand svg{flex:none;border-radius:5px}
header nav{display:flex;gap:18px}header nav a{color:var(--muted);text-decoration:none;font-size:14px}
header nav a:hover,header nav a.on{color:var(--ink)}
header nav{align-items:center}header a.gh{display:inline-flex;align-items:center;padding:2px;color:var(--muted)}header a.gh:hover{color:var(--ink)}
header .hright{display:flex;align-items:center;gap:10px;align-self:center}
header .menu{display:none;background:none;border:0;padding:6px;margin:-6px -6px -6px 0;color:var(--ink);cursor:pointer;line-height:0}
header .menu:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:6px}
@media(max-width:560px){header .wrap{align-items:center}header .menu{display:block}
header nav{display:none;order:3;flex-basis:100%;flex-direction:column;align-items:stretch;gap:0;margin-top:8px;border-top:1px solid var(--line)}
header.open nav{display:flex}header nav a{font-size:16px;padding:12px 0;border-bottom:1px solid var(--line)}}
main{padding:40px 0 24px}
h1{font-size:28px;line-height:1.2;letter-spacing:-.02em;margin:0 0 10px;font-weight:650}
h2{font-size:17px;margin:32px 0 8px}
h3{font-size:15px;margin:20px 0 4px}
.lede{color:var(--muted);margin:0 0 28px;max-width:600px}
.search{display:flex;gap:8px}
.search input{flex:1;min-width:0;font-size:17px;padding:13px 14px}
input,select,textarea{font:inherit;color:var(--ink);background:var(--field);border:1px solid var(--line);border-radius:8px;padding:9px 11px}
input:focus,select:focus,textarea:focus{outline:2px solid var(--accent);outline-offset:-1px;border-color:transparent}
button{font:inherit;font-weight:600;background:var(--accent);color:var(--accent-ink);border:0;border-radius:8px;padding:0 18px;cursor:pointer;white-space:nowrap}
.search button{padding:0 20px}
button:disabled{opacity:.55;cursor:default}
button.quiet{background:transparent;color:var(--accent);border:1px solid var(--line);padding:8px 14px}
.opts{display:flex;flex-wrap:wrap;gap:6px 18px;align-items:center;margin-top:12px;font-size:14px;color:var(--muted)}
.opts label{display:flex;align-items:center;gap:6px}
.opts input,.opts select{padding:4px 8px;font-size:14px;border-radius:6px}
.opts input[type=number]{width:72px}
.opts .check{color:var(--ink)}
.quota{font-size:13px;color:var(--muted);margin:6px 0 0;text-align:right}.quota a{color:inherit}
@media(max-width:560px){.quota{text-align:center}}  /* under the button: right edge on desktop, centred under the full-width button on phones */
.lede2{font-size:14.5px;color:var(--muted);margin:-6px 0 18px}.lede2 span{white-space:nowrap}
.example{font-size:14px;color:var(--muted);margin:10px 0 0}
.meta{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;margin-top:12px;font-size:14px}
.meta .linkbtn{padding:0;font-size:14px}
.meta .sep{color:var(--faint)}
.meta .note{font-size:14px}
.panel{margin-top:10px;padding:12px 14px;border:1px solid var(--line);border-radius:8px;background:var(--field)}
.panel .opts{margin-top:0}
#apnrow{margin-top:10px}
footer .actions{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline;margin:0 0 6px}
footer .actions .linkbtn{padding:0;font-size:13.5px;font-weight:400}
footer .actions a{text-decoration:none}
footer .actions a:hover,footer .actions .linkbtn:hover{text-decoration:underline}
footer #fb{margin-top:10px}
#out{margin-top:28px}
.result{border-top:1px solid var(--line);padding-top:22px}
.result h3{margin:0 0 4px;font-size:18px}
.dl{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 18px}
.dl a.primary{background:var(--accent);color:var(--accent-ink);text-decoration:none;font-weight:600;padding:10px 16px;border-radius:8px}
.dl a.secondary{padding:10px 4px;font-weight:500}
.tip{margin:-6px 0 18px}
.contents{font-size:14px;color:var(--muted);margin:0 0 20px;padding:0;list-style:none;display:grid;gap:3px}
.contents b{color:var(--ink);font-weight:600}
pre{margin:0;font:12.5px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted);white-space:pre-wrap}
.flags{margin:0;padding:0;list-style:none}
.flag{display:grid;grid-template-columns:76px 1fr;gap:10px;padding:8px 0;border-top:1px solid var(--line);font-size:14.5px}
.flag:first-child{border-top:0}
.lvl{font-size:11px;font-weight:700;letter-spacing:.05em;padding-top:2px}
.alert{color:var(--alert)}.caution{color:var(--caution)}.missing{color:var(--missing)}.info{color:var(--info)}
.err{color:var(--alert)}
footer{margin-top:44px;border-top:1px solid var(--line);padding:18px 0 40px;font-size:13.5px;color:var(--muted)}
footer p{margin:0 0 10px}
footer details{margin:0 0 10px}
footer summary{cursor:pointer;color:var(--accent);display:inline}
footer summary::-webkit-details-marker{display:none}
footer form{display:grid;gap:8px;margin:10px 0 4px;max-width:480px}
footer .inline{display:flex;gap:8px}footer .inline input{flex:1;min-width:0}
footer textarea{min-height:80px;resize:vertical}
footer .fine{color:var(--faint);font-size:12.5px}
.ok{color:var(--accent)}
#ff{display:grid;gap:14px;max-width:580px}
#ff label{display:grid;gap:4px;font-size:14px;color:var(--muted)}
#ff input:not([type=checkbox]),#ff select,#ff textarea{width:100%}
#ff textarea{min-height:80px;resize:vertical}
#ff button{padding:11px 18px}
#ff fieldset.checks label{display:flex;flex-direction:row;align-items:center;gap:6px;color:var(--ink);font-size:14.5px}
fieldset.checks{border:1px solid var(--line);border-radius:8px;padding:10px 14px;display:flex;flex-wrap:wrap;gap:8px 20px;margin:0}
fieldset.checks legend{font-size:13px;color:var(--muted);padding:0 4px}
fieldset.checks label{display:flex;flex-direction:row;align-items:center;gap:6px;color:var(--ink);font-size:14.5px}
fieldset.checks input{width:auto}
.panel .incl{margin-top:12px;font-size:14px}.panel .incl legend{font-size:12.5px}
.linkbtn{background:none;border:0;color:var(--accent);padding:6px 0 0;font-weight:500;font-size:14px;cursor:pointer}
#also .search{margin-top:8px}#also input{font-size:15px;padding:10px 12px}
#also button{background:transparent;color:var(--muted);border:1px solid var(--line);padding:0 12px}
.next{margin:4px 0 22px;padding:14px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.next b{font-size:14.5px}.next .note{display:block;margin:2px 0 10px}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{background:transparent;color:var(--ink);border:1px solid var(--line);border-radius:999px;padding:6px 12px;font-weight:500;font-size:14px}
.chip:hover{border-color:var(--accent)}
.chip.on{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.nextdetail{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px;max-width:620px}.nextdetail input{flex:1 1 200px;min-width:0;font-size:14px;padding:7px 10px}
.nextdetail button{padding:0 14px;font-size:14px}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:8px 10px 8px 0;border-top:1px solid var(--line);vertical-align:top}
th{color:var(--muted);font-weight:600;font-size:13px}
.tablewrap{overflow-x:auto}
ul{padding-left:20px}li{margin:5px 0}
.note{font-size:14px;color:var(--muted)}
.hp{position:absolute;left:-9999px}
.errline{margin:0 0 4px}
.picker{margin-top:16px;display:grid;gap:8px}.picker .note{margin:0}
#pickmap{height:340px;border-radius:8px;border:1px solid var(--line);overflow:hidden}
.pickbar{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;justify-content:space-between}
.pickbar button{padding:10px 16px}.pickbar button:disabled{opacity:.5}
@media(max-width:560px){#pickmap{height:300px}}
.tipline{margin:0;font-size:14px;color:var(--muted)}.tipline a{font-weight:600}
.rhead{display:grid;gap:2px}.rhead h3{font-size:20px;margin:0}
.dlwarn{margin:8px 0;padding:10px 12px;border:1px solid var(--alert);border-radius:8px;font-size:14px}.dlwarn .btns{display:inline-block;margin-top:8px}
.nsurvey{margin:10px 0 0;padding:8px 12px;border-left:4px solid var(--alert);background:color-mix(in srgb,var(--alert) 7%,transparent);font-size:14px}
.nsurvey p{margin:0 0 6px}.nsurvey ul{margin:0;padding-left:18px}.nsurvey li{margin:3px 0}
.rtop{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:18px;margin-top:14px;align-items:start}
.rtop.nopv{grid-template-columns:1fr}
@media(max-width:640px){.rtop{grid-template-columns:1fr}}
.preview{display:block;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#fff}
.preview img{display:block;width:100%;height:auto}
.ract{display:flex;flex-direction:column;gap:10px;min-width:0}
.btnp{background:var(--accent);color:var(--accent-ink);text-decoration:none;font-weight:600;padding:12px 16px;border-radius:8px;text-align:center}
.btns{text-align:center;padding:10px 16px;border:1px solid var(--line);border-radius:8px;text-decoration:none;font-weight:500}
.ract .note{margin:0}.linkbtn.inl{padding:0;font-size:inherit}
.ract .contents{margin:0}
.keep{padding:12px;border:1px solid var(--line);border-radius:8px;font-size:14px;display:grid;gap:8px;color:var(--muted);background:var(--field)}

.keep .quiet{justify-self:start;padding:8px 14px}
.keep .savef{display:flex;gap:8px;flex-wrap:wrap}.savef .news{flex-basis:100%;margin:0;color:var(--muted)}
.sh{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:26px 0 8px;font-weight:600}
.callouts{list-style:none;padding:0;margin:0;display:grid;gap:8px}
.callouts .co{padding:10px 12px;border-radius:8px;border:1px solid var(--line);border-left:3px solid var(--caution);background:var(--field);font-size:14.5px;color:var(--ink)}
.callouts .co.alert{border-left-color:var(--alert)}.callouts .co.missing{border-left-color:var(--missing)}
.facts{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:8px}
@media(max-width:560px){.facts{grid-template-columns:1fr 1fr}.fact{padding:9px 10px}.fact .fv{font-size:14.5px}}
.fact{border:1px solid var(--line);border-radius:8px;padding:10px 12px;background:var(--field);display:grid;gap:2px;min-width:0}
.fact .fl{font-size:12px;color:var(--muted)}.fact .fv{font-weight:600;font-size:15.5px;overflow-wrap:anywhere}.fact .fs{font-size:12.5px;color:var(--faint)}
.fact.ok .fv{color:var(--accent)}.fact.warn .fv{color:var(--caution)}.fact.alert .fv{color:var(--alert)}
.more{margin-top:20px}.zrules .zone{margin-top:10px}.more summary{cursor:pointer;color:var(--accent);font-size:14px}.more .flags{margin-top:8px}
.rfoot{margin-top:30px;padding-top:16px;border-top:1px solid var(--line);display:grid;gap:12px}
.rfoot .vote{margin:0;padding:0;border:0}.rfoot .firmline{margin:0}.rfoot .note{margin:0}
.rsec{margin-top:26px}.rsec h4{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:0 0 6px;font-weight:600}
.flag.plain{grid-template-columns:1fr;color:var(--ink)}
.zone{border:1px solid var(--line);border-radius:8px;padding:12px 14px;background:var(--field);margin-bottom:8px}
.zone .zt{font-weight:600}.zone .zj{color:var(--muted);font-size:14px}
.zone ul{margin:6px 0 4px;padding-left:18px;font-size:14.5px}.zone li{margin:2px 0}
.zone .src{font-size:12.5px;color:var(--faint);margin:6px 0 0}
details.files summary{cursor:pointer;color:var(--accent);font-size:14px;margin-bottom:8px}
.firmline{margin:18px 0 0}
#savebox{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;flex-basis:100%}
.dl #savebox:empty{display:none}
.savef{display:flex;gap:8px;flex-wrap:wrap}.savef input:not(.hp){flex:1 1 220px;font-size:15px}.savef button{padding:9px 14px}
.plan{display:grid;gap:4px;padding:14px 0;border-top:1px solid var(--line)}
.caps{font-size:12.5px;line-height:1.55}
.tgate{margin:10px 0 0;padding:10px 12px;border:1px solid var(--line);border-radius:8px;font-size:14px}.tgate label{align-items:flex-start;gap:8px}.tgate input{margin-top:3px;flex:none}
.ivs{display:flex;gap:18px;flex-wrap:wrap;font-size:20px;font-weight:600;margin:0 0 4px}.ivs input{margin-right:6px}
.procard{border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:18px 0}.procard .price{font-size:22px;font-weight:700;margin:0 0 6px}
.btab{width:100%;border-collapse:collapse;font-size:13px;display:block;overflow-x:auto;margin-top:8px}.btab th,.btab td{text-align:left;padding:6px 8px;border-top:1px solid var(--line);vertical-align:top}
.firmf{display:grid;gap:10px;max-width:560px}.firmf label{display:grid;gap:4px;font-size:14px}.firmf input,.firmf textarea,.firmf select{font-size:15px}
#logoprev{max-height:64px;max-width:200px;display:block;margin-top:4px}
.probar{border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin:14px 0;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.plan:first-child{border-top:0}
.plan .t{font-weight:600}.plan .acts{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center;font-size:14px}
.plan .acts button{background:none;border:0;padding:0;color:var(--muted);font-weight:500;font-size:14px;cursor:pointer}
.plan .acts button.really{color:var(--alert)}
.vote{margin-top:28px;padding-top:16px;border-top:1px solid var(--line);font-size:14px}.vote .chips{margin-top:8px}
.vote .chip{font-size:13px;padding:5px 11px}
.answer{font-size:17px;line-height:1.6;margin:0 0 8px}
.crumbs{font-size:13.5px;margin:0 0 8px}.crumbs a{color:var(--muted)}
ol{padding-left:22px}
code{font:13px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;word-break:break-all}
.cta{margin:32px 0 8px;padding:16px;border:1px solid var(--line);border-radius:8px;background:var(--field)}
.cta p{margin:0 0 12px}.cta .btn{display:inline-block;background:var(--accent);color:var(--accent-ink);text-decoration:none;font-weight:600;padding:9px 16px;border-radius:8px}
th[scope],.tablewrap th{white-space:nowrap}
@media(max-width:560px){.meta .sep,footer .actions .sep{display:none}.meta,footer .actions{gap:6px 16px}h1{font-size:24px}.search{flex-direction:column}.search button{padding:13px}main{padding-top:28px}}
/* ---- drafting-sheet look (2026-11): every page is a sheet on a drafting grid, with a ruled nav and a title block ---- */
:root{--paper:#fdfcf9;--gridline:rgba(47,93,80,.075)}
@media (prefers-color-scheme:dark){:root{--paper:#1a1a18;--gridline:rgba(134,192,171,.06)}}
body{font-family:"IBM Plex Sans",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
 background:var(--bg) linear-gradient(var(--gridline) 1px,transparent 1px) 0 0/24px 24px,linear-gradient(90deg,var(--gridline) 1px,transparent 1px) 0 0/24px 24px}
.mono{font-family:"IBM Plex Mono",ui-monospace,Menlo,monospace;letter-spacing:.02em}
.tag{font-size:11.5px;color:var(--muted);text-transform:uppercase}
input,select,textarea,button,.panel{border-radius:3px}
h1{font-weight:700}
.sheet{max-width:784px;margin:28px auto 36px;background:var(--paper);border:1.5px solid var(--ink)}
.sheet.wide{max-width:1160px}
.sheet main{padding:36px 0 8px}.sheet .wrap{max-width:none;padding:0 32px}
.sheet.wide main{padding:0}.sheet.wide main>.wrap{padding:0}
header{border-bottom:1.5px solid var(--ink)}
header .wrap{padding:0!important;align-items:stretch;gap:0;flex-wrap:nowrap;min-height:54px}
.brand{padding:0 20px;border-right:1.5px solid var(--ink);margin-right:auto;font-size:18px;font-weight:700}
header nav{gap:0;align-items:stretch}header nav a{display:flex;align-items:center;padding:0 18px;border-left:1px solid color-mix(in srgb,var(--ink) 22%,transparent);font-size:14px;color:var(--ink)}
header nav a.on,header nav a:hover{color:var(--ink);text-decoration:underline;text-underline-offset:4px}
header .hright{gap:0;align-self:stretch;align-items:stretch}header a.gh{display:none}
header a.go{display:flex;align-items:center;padding:0 20px;background:var(--ink);color:var(--paper);text-decoration:none;font-size:14px;font-weight:600;white-space:nowrap}
header .menu{margin:0;padding:0 16px;border-left:1px solid var(--line)}
@media(max-width:560px){header .wrap{flex-wrap:wrap}header nav{border-top:1.5px solid var(--ink);margin-top:0}
header nav a{border-left:0;padding:12px 18px}header a.go{display:none}}
.titleblock{display:grid;grid-template-columns:2fr 1.4fr 1fr;border-top:1.5px solid var(--ink);margin-top:40px;font-size:13px;color:var(--muted)}
.sheet.wide .titleblock{margin-top:0}
.titleblock>div{padding:12px 16px;border-right:1px solid var(--line)}.titleblock>div:last-child{border-right:0}
.titleblock b{display:block;color:var(--ink);font-size:14px;font-weight:600}.titleblock .warn{color:var(--alert)}
.titleblock p{margin:6px 0 0;font-size:13px}.titleblock a{color:var(--muted)}
.afterblock{font-size:13px;color:var(--muted);padding:14px 32px}
@media(max-width:720px){.titleblock{grid-template-columns:1fr}.titleblock>div{border-right:0;border-bottom:1px solid var(--line)}
.titleblock>div:last-child{border-bottom:0}.sheet{margin:12px 8px 20px}
.sheet .wrap{padding:0 18px}}
/* home page: full-bleed ruled rows inside the sheet */
.hero{display:grid;grid-template-columns:1fr 1.05fr;border-bottom:1.5px solid var(--ink)}
.hero .hl{padding:32px 32px 24px;border-right:1.5px solid var(--ink)}
.hero h1{font-size:46px;line-height:1.04;letter-spacing:-.02em;margin:10px 0 12px}
.hero .lede{font-size:17px;margin-bottom:14px}
.formats{display:flex;flex-wrap:wrap;gap:0;margin:18px 0 0;border:1.5px solid var(--ink);width:fit-content;max-width:100%}
.formats span{display:flex;flex-direction:column;padding:6px 12px;font-size:10.5px;color:var(--muted);text-transform:uppercase;border-right:1px solid color-mix(in srgb,var(--ink) 22%,transparent)}
.formats span:last-child{border-right:0}.formats b{font:600 13px/1.3 "IBM Plex Sans",sans-serif;color:var(--ink);text-transform:none}
.hero .lede2{margin:0 0 14px}
.hero .search input{padding:14px}
.hero .search{gap:0}.hero .search input{border:1.5px solid var(--ink);border-right:0;border-radius:3px 0 0 3px;background:var(--field)}
.hero .search button{border-radius:0 3px 3px 0;border:1.5px solid var(--ink);padding:0 18px}
.legend{display:grid;grid-template-columns:1fr 1fr;gap:5px 18px;margin-top:16px;font-size:12.5px;color:var(--muted)}
.legend span{display:flex;align-items:center;gap:8px}.legend i{flex:none;width:22px;display:inline-block}
.legend .p{border-top:2px dashed #c2352b}.legend .c{border-top:1.5px solid #9a6a3a}.legend .f{height:10px;background:#8fb0c9}.legend .w{height:10px;background:#7fb89c}
.hero .example{font-size:13px;margin-top:12px}
.hero figure{margin:0;position:relative;background:#fff;min-height:320px}
.hero figure img{width:100%;height:100%;object-fit:cover;display:block}
.hero figcaption{position:absolute;left:12px;bottom:12px;font-size:11px;background:var(--paper);border:1.5px solid var(--ink);padding:4px 9px;color:var(--ink)}
.hero figcaption a{color:var(--ink);text-decoration:none}.hero figcaption a:hover{text-decoration:underline}
.callout{position:absolute;background:var(--paper);color:var(--ink);border:1.5px solid var(--ink);padding:5px 9px;font-size:11.5px;text-transform:uppercase}
.hero figcaption{text-transform:uppercase}
.callout.k1{left:12px;top:12px}.callout.k2{right:12px;top:12px}.callout.k3{right:12px;bottom:12px}
.procard{border-radius:0!important;border:1.5px solid var(--ink)!important}
.proemail{margin:14px 0 10px}.proemail label{display:block;font-weight:600;font-size:14px;margin-bottom:4px}.proemail input{width:100%;max-width:380px;font:inherit;padding:10px 12px;border:1.5px solid var(--ink);background:#fff;border-radius:0}.proemail .fine{margin:6px 0 0}
.home #out:not(:empty){margin:0;padding:24px 32px;border-bottom:1.5px solid var(--ink)}
.strip{display:grid;grid-template-columns:repeat(4,1fr);border-bottom:1.5px solid var(--ink)}
.strip>div{padding:16px 20px;border-right:1px solid var(--line)}.strip>div:last-child{border-right:0}
.strip b{display:block;margin-top:4px;font-size:15px}.strip p{margin:4px 0 0;font-size:13.5px;color:var(--muted)}
.sheetsec{display:grid;grid-template-columns:190px 1fr;border-bottom:1.5px solid var(--ink)}
.sheetsec .no{padding:22px 20px;border-right:1.5px solid var(--ink);font-size:12px;color:var(--muted)}
.sheetsec .no b{display:block;font:700 30px/1 "IBM Plex Sans",sans-serif;color:var(--ink);margin-bottom:8px}
.sheetsec .body{padding:22px 26px}
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}.steps h3{margin:4px 0;font-size:16px}.steps p{margin:0;color:var(--muted);font-size:14.5px}
.outs{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}.outs figure{margin:0}
.outs img{width:100%;height:170px;object-fit:cover;object-position:center;border:1.5px solid var(--ink);display:block;background:#fff}
.outs figcaption{font-size:13.5px;color:var(--muted);margin-top:8px}.outs figcaption b{display:block;color:var(--ink);font-size:15px}
.procta{display:grid;grid-template-columns:200px 1fr;gap:16px;align-items:center;border:1.5px solid var(--ink);padding:12px;margin:18px 0 0}
.procta img{width:100%;height:auto;border:1px solid var(--line);display:block}.procta b{font-size:15px}.procta p{margin:4px 0 10px;color:var(--muted);font-size:14px}
.pbtn{display:inline-block;background:var(--accent);color:var(--accent-ink);padding:7px 14px;border-radius:3px;text-decoration:none;font-weight:600;font-size:14px}
@media(max-width:560px){.procta{grid-template-columns:1fr}}
.strip .striplink{margin:6px 0 0;font-size:11.5px}
.plans2{display:grid;grid-template-columns:1fr 1fr;border:1.5px solid var(--ink)}.plans2>div{padding:18px 20px}
.plans2>div+div{border-left:1.5px solid var(--ink);background:color-mix(in srgb,var(--accent) 8%,var(--paper))}
.plans2 .price{font-size:30px;font-weight:700;margin:2px 0}.plans2 .price small{font-size:14px;color:var(--muted);font-weight:500}
.plans2 ul{padding-left:18px;margin:8px 0 0;color:var(--muted);font-size:14.5px}
@media(max-width:860px){.hero{grid-template-columns:1fr}.hero .hl{border-right:0;border-bottom:1.5px solid var(--ink)}
.strip{grid-template-columns:1fr 1fr}.strip>div:nth-child(2){border-right:0}.strip>div:nth-child(-n+2){border-bottom:1px solid var(--line)}
.sheetsec{grid-template-columns:1fr}.sheetsec .no{border-right:0;border-bottom:1px solid var(--line);padding:14px 20px}
.sheetsec .no b{display:inline;font-size:20px;margin-right:8px}.steps{grid-template-columns:1fr}.outs{grid-template-columns:1fr}.outs img{height:auto;max-height:260px}.plans2{grid-template-columns:1fr}
.plans2>div+div{border-left:0;border-top:1.5px solid var(--ink)}}
@media(max-width:560px){.hero .hl{padding:24px 18px}.hero h1{font-size:32px}
.formats{border:0;gap:6px;width:auto}.formats span{padding:5px 9px;border:1.5px solid var(--ink)!important}.legend{grid-template-columns:1fr}
.hero .search{flex-direction:column;gap:8px}.hero .search input{border-right:1.5px solid var(--ink);border-radius:3px}.hero .search button{border-radius:3px;padding:12px}
.home #out:not(:empty){padding:18px}.afterblock{padding:12px 18px}}
.aicard{display:grid;grid-template-columns:1fr auto;gap:18px 32px;align-items:center;padding:20px 26px;border-bottom:1.5px solid var(--ink)}
.aicard .aiask{font-size:18px;font-weight:600;margin:6px 0 4px;color:var(--ink)}.aicard .aians{margin:0;color:var(--muted);font-size:14.5px}
.aigo{text-align:right;max-width:260px}.aigo .fine{margin:8px 0 0;font-size:11.5px}
.aibtn{display:inline-flex;align-items:center;gap:8px;padding:11px 18px;border:1.5px solid var(--ink);border-radius:3px;background:#fff;color:#000;text-decoration:none;font-weight:600;white-space:nowrap}
.aibtn:hover{background:var(--paper)}.oailogo{display:block;width:24px;height:24px;margin:-3px 0}
.aicard.compact{border:1.5px solid var(--ink);margin:16px 0;padding:14px 18px}
@media(max-width:700px){.aicard{grid-template-columns:1fr;padding:18px}.aigo{text-align:left;max-width:none}}
/* the app at /plans: plain working sections inside the same sheet */
.appsec{padding:24px 32px;border-bottom:1.5px solid var(--ink)}.appsec h1{font-size:26px;margin:0 0 14px}.appsec h2{font-size:20px;margin:0 0 4px}
.appsec[hidden]{display:none}.app .search input{border:1.5px solid var(--ink);border-right:0;border-radius:3px 0 0 3px;background:var(--field)}
.app .search{gap:0}.app .search button{border-radius:0 3px 3px 0;border:1.5px solid var(--ink);padding:0 18px}#also .search{gap:8px}#also .search input{border-right:1.5px solid var(--ink);border-radius:3px}#also .search button{border-radius:3px}
.appout:not(:empty){padding:24px 32px;border-bottom:1.5px solid var(--ink)}.appout .result{border-top:0;padding-top:0}
.planbar{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 32px;border-bottom:1.5px solid var(--ink);font-size:14px}
.planbar[hidden]{display:none}.planbar>a:first-child{color:var(--ink);text-decoration:none}.planbar>a:first-child:hover{text-decoration:underline}
#plist .plan a.t{color:var(--ink);font-weight:600;text-decoration:none}#plist .plan a.t:hover{text-decoration:underline}
#plist .plan .acts button.again{color:var(--accent)}#signbox{margin-top:14px}#mlede{margin:0 0 6px}
.inapp .titleblock{margin-top:0}
header .mgo{display:none!important}
.promo{border:1.5px solid var(--ink);background:color-mix(in srgb,var(--accent) 10%,var(--paper));padding:10px 14px;margin:14px 0 0;font-size:15px}
.pricegrid{display:grid;grid-template-columns:1fr 1.7fr;border:1.5px solid var(--ink);margin:18px 0}
.pricegrid .procard{border:0!important;border-left:1.5px solid var(--ink)!important;margin:0;background:color-mix(in srgb,var(--accent) 6%,var(--paper))}
.freecard{padding:16px 18px}.freecard .price,.procard .price{font-size:26px;font-weight:700;margin:2px 0 6px}.freecard ul{padding-left:18px;color:var(--muted);font-size:14.5px}
@media(max-width:700px){.pricegrid{grid-template-columns:1fr}.pricegrid .procard{border-left:0!important;border-top:1.5px solid var(--ink)!important}}
@media(max-width:560px){.appsec,.appout:not(:empty){padding:18px}.planbar{padding:10px 18px}.app .search{flex-direction:column;gap:8px}
.app .search input{border-right:1.5px solid var(--ink);border-radius:3px}.app .search button{border-radius:3px;padding:12px}
header .mgo{display:flex!important;font-weight:600}}
"""

REPO_URL = "https://github.com/hthillman/site-base-plan"
CHATGPT_APP_URL = "https://chatgpt.com/plugins/plugin_asdk_app_6ae518a276648191910764059523510b"  # the published ChatGPT app
GITHUB_ICON = (f'<a class="gh" href="{REPO_URL}" target="_blank" rel="noopener" aria-label="Source code on GitHub" title="Open source on GitHub">'
               '<svg viewBox="0 0 16 16" width="17" height="17" aria-hidden="true" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 '
               '5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 '
               '1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 '
               '0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 '
               '3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg></a>')

NAV = [("/", "Base plan"), ("/about", "About"), ("/sources", "Sources"), ("/privacy", "Privacy")]


SITE_URL = os.environ.get("SITE_URL", "").rstrip("/")  # canonical origin, e.g. https://basesheet.site
def zoning_counts() -> dict | None:
    """{"jurisdictions", "with_rules", "states"} where the hosted zoning registry is present, else None."""
    try:
        from .zoning.coverage_page import counts
    except ImportError:
        return None
    return counts()


def _zoning_words() -> str:
    """'zoning where covered, ' in the homepage feature list (hosted build only), linked to the coverage list."""
    return '<a href="/zoning">zoning</a> where covered, ' if zoning_counts() else ""


ZONING_LINK = ' · <a href="/zoning">Zoning by city</a>' if importlib.util.find_spec("sitekit.zoning") else ""  # hosted build only

DEFAULT_DESCRIPTION = ("Free planning-level site context from public data for any US address: parcel lines, LiDAR contours, slopes, soils, "
                       "FEMA flood zones, wetlands and aerial, as DXF, SketchUp terrain, LandXML, GIS and PDF.")


def title_block(extra: str = "") -> str:
    """The footer, drawn like a drawing's title block (every page)."""
    links = ('<a href="/guides">Guides</a> · <a href="/parcels">Parcel data by state</a>' + ZONING_LINK + TERMS_LINK
             + ' · <a href="/privacy">Privacy</a>' + (' · ' + firms_link() if firms_link() else '') + f' · <a href="{REPO_URL}">Open source</a>')
    contact = CONTACT_HTML or '<a href="/#fbtoggle">Send feedback</a>'
    try:
        from .terms import OPERATOR

        builder = f'<p>{escape(OPERATOR.split(", a ")[0])} · Olympia, WA</p>'
    except ImportError:
        builder = ""
    return (f'<footer class="titleblock"><div><b>Basesheet</b>Site base maps from public data{builder}<p>{links}</p>{extra}</div>'
            '<div><b class="warn">Not a survey</b>Planning-level public data. Not a certified site plan or for permit submission.</div>'
            f'<div><span class="mono tag">Contact</span><b>{contact}</b></div></footer>')


def _public_nav() -> list[tuple[str, str]]:
    return ([("/pricing", "Pricing")] if pro_live() else []) + ([("/zoning", "Zoning")] if zoning_counts() else []) + NAV[1:3]


def _app_nav(signed_in: bool) -> list[tuple[str, str]]:
    return ([("/plans", "Plans")] + ([("/plans/batch", "Batch")] if pro_live() else [])
            + [("/plans/settings", "Settings" if signed_in else "Sign in")])


def layout(title: str, active: str, body: str, script: str = "", description: str = DEFAULT_DESCRIPTION,
           jsonld: list[dict] | None = None, app: str = "") -> str:
    """Every page. `app` (plans, batch, settings) switches the header to the app's tabs."""
    from .accounts import can_sign_up, current_email

    signed = bool(current_email())
    try:
        from flask import request

        via_ai = request.args.get("via") == "ai"  # opened from ChatGPT or Claude: no links to buying anything (store rules)
    except RuntimeError:
        via_ai = False
    if app:
        nav = [x for x in _app_nav(signed) if not (via_ai and x[0] == "/plans/batch")] + (
            [] if signed or via_ai or not pro_live() else [("/pricing", "Pricing")])
        go = '<a class="go" href="/plans?new">New plan +</a>'
    else:
        nav = _public_nav() + ([] if signed or not can_sign_up() else [("/plans/settings", "Sign in")])
        go = f'<a class="go" href="/plans">{"My plans" if signed else "Build a plan"} →</a>'
    mgo = go.replace('class="go"', 'class="mgo"')  # the same link inside the phone menu, where the black cell is hidden
    links = "".join(f'<a href="{h}" class="{"on" if h == active else ""}">{escape(t)}</a>' for h, t in nav) + mgo
    url = f"{SITE_URL}{active}" if SITE_URL else active
    og_img = f"{SITE_URL}/og.png" if SITE_URL else "/og.png"
    ld = "".join(f'<script type="application/ld+json">{json.dumps(j, separators=(",", ":"))}</script>' for j in (jsonld or []))
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{escape(url)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:site_name" content="Basesheet">
<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{escape(url)}"><meta property="og:image" content="{escape(og_img)}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="color-scheme" content="light dark">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{CSS}</style>
{ld}
<script>window.va=window.va||function(){{(window.vaq=window.vaq||[]).push(arguments)}};</script><script src="/static/signin-code.js" defer></script>
<script defer src="/_vercel/insights/script.js"></script>
</head><body class="{"home" if active == "/" else "inapp" if app else ""}">
<div class="sheet{" wide" if active == "/" or app else ""}">
<header><div class="wrap"><a class="brand" href="/"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="22" height="22" aria-hidden="true" focusable="false"><rect width="32" height="32" rx="6" fill="#2f5d50"/><path d="M6 23c4-1 6-5 10-5s6 3 10 2" fill="none" stroke="#fbfaf7" stroke-width="2" stroke-linecap="round"/><path d="M6 17c4-1 6-5 10-5s6 3 10 2" fill="none" stroke="#fbfaf7" stroke-width="2" stroke-linecap="round" opacity=".6"/><rect x="9" y="7" width="14" height="18" rx="1" fill="none" stroke="#e8a64c" stroke-width="2" stroke-dasharray="4 2"/></svg>Basesheet</a><nav id="sitenav" aria-label="Site">{links}</nav><div class="hright">{GITHUB_ICON}{go}<button type="button" class="menu" aria-expanded="false" aria-controls="sitenav" aria-label="Menu" onclick="var h=this.closest('header'),o=h.classList.toggle('open');this.setAttribute('aria-expanded',o)"><svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true"><path d="M3 5.5h14M3 10h14M3 14.5h14" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg></button></div></div></header>
<main><div class="wrap">{body}</div></main>{title_block()}
</div>
{script}
</body></html>"""
    return html.replace('href="/pricing"', 'href="/pricing?via=ai"') if via_ai else html


def _samples() -> dict:
    try:
        return json.loads(SAMPLES.read_text())
    except Exception:  # noqa: BLE001
        return {}


def _hero_lede() -> str:
    layers = ('Parcel lines, LiDAR contours, flood zones, wetlands, soils and <a href="/zoning">zoning</a> (where covered)'
              if zoning_counts() else "Parcel lines, LiDAR contours, flood zones, wetlands and soils")
    return layers + " for any US property. All from public data, in about 30 seconds."


def _zoning_strip() -> str:
    c = zoning_counts()
    return f"{c['jurisdictions']} places" if c else "Where published"


CHATGPT_LOGO = Path(__file__).parent / "static" / "openai-blossom.svg"  # OpenAI's own file, unaltered (openai.com/brand)


def _chatgpt_card(compact: bool = False) -> str:
    """The Basesheet app in ChatGPT: an example question and a link to the app's listing."""
    logo = ('<img src="/static/openai-blossom.svg" alt="" width="24" height="24" class="oailogo">' if CHATGPT_LOGO.exists() else "")
    ask = ("" if compact else '<p class="aiask">“Flood zone, lot size and zoning for 500 Capitol Way S, Olympia, WA? I need CAD files too.”</p>'
           '<p class="aians">Basesheet answers in the chat with the key facts and a link to the files.</p>')
    return (f'<section class="aicard{" compact" if compact else ""}"><div class="aiq"><span class="mono tag">Basesheet in ChatGPT</span>{ask}</div>'
            f'<div class="aigo"><a class="aibtn" href="{CHATGPT_APP_URL}" data-ev="chatgpt_app">{logo}Open in ChatGPT →</a>'
            '<p class="fine">Free, no account needed.</p></div></section>')


def _plans_section() -> str:
    """Free vs Pro, numbered like the sheet's other sections; free only when Pro isn't on sale."""
    anon, acct = _allowances()
    free = (f"{anon} plans a month, {acct} with a free account" if anon and acct else "Free for everyday use")
    pro = ""
    if pro_live():
        try:
            from .billing import price

            m = price("month")
        except ImportError:
            m = None
        amt = f"${m['amount']:g}" if m else "Pro"
        pro = (f'<div><div class="mono tag">Pro</div><div class="price">{amt}<small> /month</small></div><ul><li>Unlimited plans</li>'
               '<li>Your office title block on every sheet</li><li>Batch runs of up to 50 sites</li><li>Experimental zoning test fits</li></ul>'
               '<p style="margin:12px 0 0"><a class="pbtn" href="/pricing">Get Pro</a></p>'
               + (f'<p class="fine" style="margin:6px 0 0">Teams of 3 or more? {CONTACT_HTML}</p>' if CONTACT_HTML else '') + '</div>')
    return ('<section class="sheetsec"><div class="no mono"><b>04</b>Plans</div><div class="body"><div class="plans2"'
            + ('' if pro else ' style="grid-template-columns:1fr"') + '>'
            f'<div><div class="mono tag">Free</div><div class="price">$0</div><ul><li>{escape(free)}</li><li>Every file format</li>'
            '<li>Zoning lookup where covered</li><li>Open source: <a href="' + REPO_URL + '">run your own copy</a></li></ul></div>'
            + pro + '</div></div></section>')


def _tool_form(parcel_states: list[str]) -> str:
    """The base plan form (address, extra parcels, options), used on /plans."""
    states_sorted = sorted(STATES.items(), key=lambda kv: kv[1])
    opts = '<option value="">Auto</option>' + "".join(f'<option value="{k}">{escape(v)}</option>' for k, v in states_sorted)
    from .config import load_config

    _cfg = load_config()
    layer_lines = "\n".join(f"{st.name} = {st.name}" for k, st in _cfg.layers.items() if not k.startswith("tf_"))
    return f"""
<form id="gate" hidden class="search">
<input name="code" type="password" autocomplete="current-password" placeholder="Access code" required aria-label="Access code">
<button>Continue</button>
</form>
<p id="gateerr" class="err" hidden>That code didn't work.</p>

<form id="f">
<div class="search">
<input name="query" placeholder="Street address, parcel number or coordinates" required autofocus aria-label="Street address, parcel number or coordinates" autocomplete="street-address">
<button id="go">Build base plan</button>
</div>
<div id="also"></div>
<p class="fine" id="alsonote" hidden>Combining works where Basesheet has parcel lines (<a href="/parcels">see which counties</a>). Elsewhere the plan covers the first address only.</p>
<p id="quota" class="quota" hidden aria-live="polite"></p>
<div id="apnrow" class="opts" hidden>
<label>State <select name="state" aria-label="State (needed for parcel numbers)">{opts}</select></label>
<label>County <input name="county" placeholder="if needed" style="width:130px"></label>
</div>
<div class="meta">
<button type="button" class="linkbtn" id="addparcel">+ Add parcel</button>
<span class="sep" aria-hidden="true">·</span>
<span id="optsum" class="note"></span>
<button type="button" class="linkbtn" id="optbtn" aria-expanded="false" aria-controls="optpanel">Change</button>
</div>
{('<div id="tgate" class="tgate" hidden><label class="check"><input type="checkbox" id="tgcheck"> ' + TERMS_GATE_TEXT + '</label></div>') if TERMS_ON else ''}
<div id="optpanel" class="panel" hidden>
<div class="opts">
<label>Buffer <input name="buffer" type="number" value="100" min="0" max="1000" step="10"> ft</label>
<label>Contours <select name="interval"><option value="1">1 ft</option><option value="2" selected>2 ft</option><option value="5">5 ft</option></select></label>
<label>Layers <select name="layers" aria-label="CAD layer names"><option value="default">Default (SITE-*)</option><option value="ncs">NCS-style (V-PROP-LINE…)</option><option value="custom">Custom…</option></select></label>
<label id="tfwrap" class="check" hidden><input type="checkbox" name="testfit"> Apartment test fit <span id="tftag">(experimental, Thurston Co. WA)</span></label>
<p id="tfnote" class="note" hidden>Test fits are part of <a href="/pricing">Basesheet Pro</a>.</p>
</div>
<fieldset class="checks incl"><legend>Include (fewer layers can be faster)</legend>
<label><input type="checkbox" id="inc-aerial" data-k="aerial" checked> Aerial</label>
<label><input type="checkbox" id="inc-soils" data-k="soils" checked> Soils</label>
<label><input type="checkbox" id="inc-flood" data-k="flood" checked> Flood zones</label>
<label><input type="checkbox" id="inc-wetland" data-k="wetland" checked> Wetlands</label>
<label><input type="checkbox" id="inc-massing" data-k="massing" checked> 3D massing</label>
</fieldset>
<div id="layermap" hidden>
<label class="note" style="display:block;margin:12px 0 4px">Your layer names: edit the right side of each line. Saved in this browser.</label>
<textarea name="layer_map" rows="10" spellcheck="false" style="width:100%;font:12.5px/1.5 ui-monospace,Menlo,monospace">{escape(layer_lines)}</textarea>
</div>
</div>
</form>
"""


TOOL_JS = """<script>
const f=document.getElementById('f'),out=document.getElementById('out'),go=document.getElementById('go');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const NEEDS_CODE=__NEEDS_CODE__;
const TESTFIT=__TESTFIT__;
const PRO_LIVE=__PROLIVE__;let IS_PRO=false;
const VIA_AI=new URLSearchParams(location.search).get('via')==='ai';  // opened from ChatGPT/Claude: no Pro upsell (app store rules)
const REPO='__REPO__';
if(TESTFIT&&(PRO_LIVE||new URLSearchParams(location.search).has('beta')))document.getElementById('tfwrap').hidden=false;
if(TESTFIT&&PRO_LIVE){document.getElementById('tftag').textContent='(experimental, Pro)';
 fetch('/api/billing/status').then(r=>r.json()).then(s=>{IS_PRO=!!s.pro}).catch(()=>{});
 f.testfit.addEventListener('change',()=>{if(f.testfit.checked&&!IS_PRO){f.testfit.checked=false;document.getElementById('tfnote').hidden=false}})}
const looksApn=v=>/^[0-9A-Za-z][0-9A-Za-z.\\- ]{4,}$/.test(v)&&!/[A-Za-z]{3,}/.test(v)&&/[0-9]{5}/.test(v.replace(/\\D/g,''));
const alsoBox=document.getElementById('also');
document.getElementById('addparcel').onclick=()=>{if(alsoBox.children.length>=4)return;document.getElementById('alsonote').hidden=false;
 const row=document.createElement('div');row.className='search';
 row.innerHTML='<input name="also" placeholder="Another parcel to combine into one site (same state, up to 5)" aria-label="Another parcel"><button type="button" aria-label="Remove">Remove</button>';
 row.querySelector('button').onclick=()=>{row.remove();document.getElementById('addparcel').hidden=false;if(!alsoBox.children.length)document.getElementById('alsonote').hidden=true};alsoBox.appendChild(row);row.querySelector('input').focus();
 if(alsoBox.children.length>=4)document.getElementById('addparcel').hidden=true;};
// Options: one summary line; the controls open in place. Non-default choices are remembered.
const sum=document.getElementById('optsum'),panel=document.getElementById('optpanel'),optbtn=document.getElementById('optbtn');
const LAYER_LABEL={default:'SITE-* layers',ncs:'NCS-style layers',custom:'custom layers'};
['buffer','interval'].forEach(n=>{const v=(()=>{try{return localStorage.getItem('sitekit-'+n)}catch(e){return null}})();if(v)f[n].value=v;});
const INC=[...document.querySelectorAll('.incl input')],INC_LABEL={aerial:'aerial',soils:'soils',flood:'flood',wetland:'wetlands',massing:'massing'};
try{(JSON.parse(localStorage.getItem('sitekit-skip')||'[]')).forEach(k=>{const c=INC.find(i=>i.dataset.k===k);if(c)c.checked=false})}catch(e){}
const skipped=()=>INC.filter(i=>!i.checked).map(i=>i.dataset.k);
INC.forEach(i=>i.addEventListener('change',()=>{updSum();try{localStorage.setItem('sitekit-skip',JSON.stringify(skipped()))}catch(e){}}));
function updSum(){const sk=skipped();sum.textContent=(f.buffer.value||0)+' ft buffer · '+f.interval.value+' ft contours · '+LAYER_LABEL[f.layers.value]+(sk.length?' · no '+sk.map(k=>INC_LABEL[k]).join(', '):'');}
['buffer','interval','layers'].forEach(n=>f[n].addEventListener('change',()=>{updSum();if(n!=='layers'){try{localStorage.setItem('sitekit-'+n,f[n].value)}catch(e){}}}));
f.buffer.addEventListener('input',updSum);
optbtn.onclick=()=>{const open=panel.hidden;panel.hidden=!open;optbtn.textContent=open?'Done':'Change';optbtn.setAttribute('aria-expanded',open)};
const lm=document.getElementById('layermap');
const LS={get:k=>{try{return localStorage.getItem(k)}catch(e){return null}},set:(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}}};
if(LS.get('sitekit-layers'))f.layers.value=LS.get('sitekit-layers');
if(LS.get('sitekit-layermap'))f.layer_map.value=LS.get('sitekit-layermap');
const syncLayers=()=>{lm.hidden=f.layers.value!=='custom';LS.set('sitekit-layers',f.layers.value)};
f.layers.addEventListener('change',syncLayers);syncLayers();updSum();
f.layer_map.addEventListener('input',()=>LS.set('sitekit-layermap',f.layer_map.value));
f.query.addEventListener('input',()=>{document.getElementById('apnrow').hidden=!looksApn(f.query.value.trim())});
const gate=document.getElementById('gate');let CODE='';
const getStored=()=>{try{return localStorage.getItem('sitekit-code')||''}catch(e){return ''}};
const setStored=v=>{try{v?localStorage.setItem('sitekit-code',v):localStorage.removeItem('sitekit-code')}catch(e){}};
async function tryCode(c){const r=await fetch('/api/check',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:c})});return r.ok}
function unlock(c){CODE=c;setStored(c);gate.hidden=true;f.hidden=false}
if(NEEDS_CODE){f.hidden=true;const s=getStored();
 (s?tryCode(s):Promise.resolve(false)).then(ok=>{if(ok)unlock(s);else{setStored('');gate.hidden=false;gate.code.focus()}});
 gate.onsubmit=async e=>{e.preventDefault();const c=gate.code.value.trim();
  if(await tryCode(c))unlock(c);else document.getElementById('gateerr').hidden=false}}
// Monthly allowance reached: explain, and offer the free sign-in (no account) or what's next (account).
function showLimit(err){track('limit_hit');const i=err.info||{};
 const self=' Or <a href="'+REPO+'">run the open-source version</a> yourself, with no limits.';
 const pro=(PRO_LIVE?(VIA_AI?'<a href="/pricing?via=ai">Plans and pricing</a>':'<a href="/pricing">Pro</a> includes unlimited plans.'):'Need more? <a href="/firms">Tell us how you use it</a> and we\\'ll be in touch about unlimited plans.')+self;
 out.innerHTML='<div class="result"><div class="keep ask limitbox"><span><b>'+esc(err.message)+'</b></span>'+
  (err.limit==='anon'?'<form class="savef" id="limf"><input type="email" name="email" required maxlength="254" placeholder="Your email" aria-label="Email"><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><button>Email me a sign-in link</button><label class="check fine news"><input type="checkbox" name="news" checked> Email me occasional product news</label></form><span class="fine">Then build again here.</span>':'<span>'+pro+'</span>')+'</div></div>';
 const lf=document.getElementById('limf');if(lf)lf.onsubmit=async e=>{e.preventDefault();
  const r=await fetch('/api/auth/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:lf.email.value,website:lf.website.value,news:!!(lf.news&&lf.news.checked)})});
  const k=await r.json().catch(()=>({})),em=lf.email.value;const sp=document.createElement('span');lf.replaceWith(sp);
  if(r.ok){sp.className='ok';sp.innerHTML='Check your email for the sign-in link (good for 30 minutes).'+(k.dev_link?' <a href="'+esc(k.dev_link)+'">Dev: open link</a> (code '+esc(k.dev_code)+')':'');window.bsCode&&bsCode(sp,em,{back:'/'})}
  else{sp.className='err';sp.textContent=k.error||'Something went wrong.'}}}
// Plans this calendar month from this browser (a number only, no ID): usage stats and the monthly allowance.
const thisMonth=()=>new Date().toISOString().slice(0,7);
const monthPlans=()=>{const v=(LS.get('sitekit-month')||'').split(':');return v[0]===thisMonth()?+(v[1]||0):0};
// Free allowance line under the Build button: only while monthly limits are on (QUOTA set), never for Pro.
const QUOTA=__QUOTA__;let quota=null;
function showQuota(){const el=document.getElementById('quota');if(!el||!quota)return;
 const signed=quota.used!==undefined,allow=signed?quota.allowance:quota.anon_allowance,used=signed?quota.used:monthPlans();
 if(!allow){el.hidden=true;return}const left=Math.max(0,allow-used);
 el.innerHTML=left+' of '+allow+' free plans left this month'+(signed?'':' · more with a free account')+(PRO_LIVE?(VIA_AI?' · <a href="/pricing?via=ai">Plans and pricing</a>':' · <a href="/pricing">Unlimited with Pro</a>'):'');el.hidden=false}
if(QUOTA)fetch('/api/me').then(r=>r.json()).then(m=>{quota=m.quota||null;showQuota()}).catch(()=>{});
// First build: a one-time checkbox (remembered per Terms version) before anything runs.
const TV='__TERMS_VERSION__',tgate=document.getElementById('tgate');let TOK=!TV||LS.get('sitekit-terms')===TV;
if(tgate)document.getElementById('tgcheck').onchange=e=>{if(!e.target.checked)return;TOK=true;LS.set('sitekit-terms',TV);tgate.hidden=true;f.requestSubmit()};
f.onsubmit=async e=>{e.preventDefault();if(!TOK){tgate.hidden=false;document.getElementById('tgcheck').focus();return}
 go.disabled=true;go.textContent='Working…';
 const body=Object.fromEntries(new FormData(f));body.testfit=f.testfit.checked;body.code=CODE;body.rebuild=REBUILD;REBUILD='';body.skip=skipped();track('run_start');
 const first=LS.get('sitekit-first');body.prior=+(LS.get('sitekit-plans')||0);body.mprior=monthPlans();body.since=first?Math.max(0,Math.round((Date.now()-Date.parse(first))/864e5)):null;
 body.also=[...alsoBox.querySelectorAll('input')].map(i=>i.value.trim()).filter(Boolean);
 out.innerHTML='<div class="result"><pre id="log">Starting…</pre></div>';
 const log=document.getElementById('log');const lines=[];
 try{
  const r=await fetch('/api/run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  if(r.status===429)throw new Error('Too many runs from your network in the last few minutes. Give it a moment and try again.');
  if(!r.ok){const j=await r.json().catch(()=>({error:'Request failed ('+r.status+')'}));const e=new Error(j.error);e.limit=j.limit;e.info=j;throw e}
  const rd=r.body.getReader(),dec=new TextDecoder();let buf='';
  for(;;){const {done,value}=await rd.read();if(done)break;buf+=dec.decode(value,{stream:true});
   let i;while((i=buf.indexOf('\\n'))>=0){const ev=JSON.parse(buf.slice(0,i));buf=buf.slice(i+1);handle(ev)}}
 }catch(err){if(err.limit){showLimit(err);go.disabled=false;go.textContent='Build base plan';return}
  track('run_error');out.innerHTML='<div class="result"><p class="errline"><b class="err">Couldn\\'t build this site.</b> '+esc(err.message)+'</p>'+
  ((err.suggestions||[]).length?'<div class="chips">'+err.suggestions.map(s=>'<button type="button" class="chip sugg">'+esc(s)+'</button>').join('')+'</div>':'')+
  (err.pick?'<div class="picker"><p class="note"><b>Can’t find it?</b> Click the site on the map, then build.</p><div id="pickmap" role="application" aria-label="Map: click to choose the site"></div>'+
   '<div class="pickbar"><span id="pickll" class="note">No point chosen yet.</span><button type="button" id="pickgo" disabled>Build base plan here</button></div></div>':'')+'</div>';
  out.querySelectorAll('.sugg').forEach(b=>b.onclick=()=>{f.query.value=b.textContent;f.requestSubmit()});
  if(err.pick)openPicker(err.near)}
 go.disabled=false;go.textContent='Build base plan';
 function handle(ev){
  if(ev.log){lines.push(ev.log);log.textContent=lines.join('\\n')}
  if(ev.error){const e=new Error(ev.error);e.suggestions=ev.suggestions||[];e.near=ev.near||null;e.pick=!!ev.pick;throw e}
  if(ev.result){if(quota&&quota.used!==undefined)quota.used++;setTimeout(showQuota,0);LS.set('sitekit-plans',String(+(LS.get('sitekit-plans')||0)+1));LS.set('sitekit-month',thisMonth()+':'+(monthPlans()+1));if(!LS.get('sitekit-first'))LS.set('sitekit-first',new Date().toISOString().slice(0,10));render(ev.result);onDone(ev.result)}}
};
function render(j){
 const order={missing:0,alert:1,caution:2,info:3};
 const zcovered=j.zoning&&j.zoning.details&&j.zoning.details.length;
 const fl=j.flags.filter(x=>x.kind!=='zoning'||!zcovered);
 const warn=fl.filter(x=>x.level!=='info').sort((a,b)=>order[a.level]-order[b.level]);
 const info=fl.filter(x=>x.level==='info');
 const pv=j.files.preview,pdf=j.files.pdf;
 const facts=(j.facts||[]).map(f=>'<div class="fact '+esc(f.tone)+'"><span class="fl">'+esc(f.label)+'</span><span class="fv">'+esc(f.value)+'</span>'+(f.sub?'<span class="fs">'+esc(f.sub)+'</span>':'')+'</div>').join('');
 out.innerHTML='<div class="result">'+
 '<div class="rhead"><h3>Base plan ready</h3><span class="note">'+esc(j.title||'')+' · built in '+j.seconds+' s</span></div>'+
  '<p class="nsurvey"><b>Not a survey or a certified site plan. Not for permit submission.</b> Parcel lines are assessor tax lines, not property boundaries, and areas are approximate. Before relying on any line, area or elevation, <a href="/guides/when-you-need-a-surveyor">hire a licensed land surveyor</a>, and confirm zoning and flood zones with the jurisdiction.</p>'+
 '<div class="rtop'+(pv?'':' nopv')+'">'+
  (pv?'<a class="preview" href="'+esc(pdf||pv)+'" target="_blank" rel="noopener" title="Open the PDF" data-ev="open_pdf"><img src="'+esc(pv)+'" alt="Preview of the base plan sheet"></a>':'')+
  '<div class="ract">'+
   '<a class="btnp" href="'+esc(j.files.zip)+'" data-ev="download_zip">Download files (.zip)</a>'+
   '<p class="dlwarn" id="dlwarn" hidden><b>Before you download:</b> these CAD and GIS files are not survey data or a certified site plan. Lines and areas come from public GIS and can be tens of feet off. Get a survey before design, fencing, grading or permits that depend on them. <a class="btns" id="dlgo" href="'+esc(j.files.zip)+'">I understand, download</a></p>'+
   (pdf?'<a class="btns" href="'+esc(pdf)+'" target="_blank" rel="noopener" data-ev="open_pdf">Open the PDF</a>':'')+
   (TIP_URL?'<p class="tipline">Saved you an hour? <a href="'+TIP_URL+'" target="_blank" rel="noopener" data-ev="tip_click">Chip in for hosting</a></p>':'')+
   '<p class="note">CAD, SketchUp, Civil 3D, GIS and PDF in one zip. <button type="button" class="linkbtn inl" id="whatsin" aria-expanded="false" aria-controls="contents">What’s inside</button></p>'+
   '<ul class="contents" id="contents" hidden>'+
   '<li><b>AutoCAD / Civil 3D</b> · site.dxf, surface.xml (LandXML)</li>'+
   '<li><b>SketchUp</b> · File › Import › terrain.dae; site-local.dxf for linework</li>'+
   '<li><b>Rhino, Blender</b> · terrain.obj</li>'+
   '<li><b>GIS</b> · gis/*.geojson, dem.tif</li>'+
   '<li><b>Google Earth</b> · site.kml</li>'+
   '<li><b>Everyone</b> · site-summary.pdf, provenance.md, HOW-TO-OPEN.txt</li></ul>'+
   '<div class="keep" id="savebox"><span>Download links expire in 2 days.</span></div>'+
  '</div></div>'+
 (warn.length?'<h4 class="sh">Needs a look</h4><ul class="callouts">'+warn.map(x=>'<li class="co '+x.level+'">'+esc(x.text)+'</li>').join('')+'</ul>':'')+
 (facts?'<h4 class="sh">At a glance</h4><div class="facts">'+facts+'</div>':'')+
 zoningBox(j.zoning)+
 '<details class="more"><summary>All findings and sources ('+info.length+')</summary><ul class="flags">'+
  info.map(x=>'<li class="flag plain"><span>'+esc(x.text)+'</span></li>').join('')+
  '</ul><p class="note">Every layer’s source, date and limits are in provenance.md inside the zip.</p></details>'+
 '<div class="rfoot">'+nextRow(j.zoning)+
  (PRO_LIVE&&!VIA_AI&&!IS_PRO?'<div class="procta"><a href="/pricing" data-ev="firms_click"><img src="/static/out-sheet.jpg" alt="A sheet with an office title block" width="900" height="582"></a><div><b>Put your office’s title block on this sheet</b><p>Basesheet Pro adds your title block and CAD layers to every plan, plus unlimited plans and batch runs of up to 50 sites.</p><a class="pbtn" href="/pricing" data-ev="firms_click">See Pro</a></div></div>':PRO?'<p class="note firmline">Using this at a firm? I’m working with a few offices on test fits, title blocks and batch runs. <a href="/firms" data-ev="firms_click">Tell me what you need</a>.</p>':'')+
 '</div></div>';
 const wi=document.getElementById('whatsin');wi.onclick=()=>{const c=document.getElementById('contents');c.hidden=!c.hidden;wi.setAttribute('aria-expanded',!c.hidden)};
 RUN_STATE=j.state||'';track('run_done');
 wireNext(j.state);wireSave(j);wireDl();
 try{out.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'})}catch(e){}}
const TIP_URL="__TIP_URL__";
function loadLeaflet(){if(window.L)return Promise.resolve();return new Promise((ok,bad)=>{
 const c=document.createElement('link');c.rel='stylesheet';c.href='https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css';document.head.appendChild(c);
 const s=document.createElement('script');s.src='https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js';s.onload=ok;s.onerror=bad;document.head.appendChild(s)})}
async function openPicker(near){
 try{await loadLeaflet()}catch(e){document.getElementById('pickll').textContent='The map didn’t load. Paste coordinates (lat, lon) from any map instead.';return}
 const m=L.map('pickmap',{scrollWheelZoom:true}).setView(near?[near.lat,near.lon]:[39.5,-98.35],near?Math.min(near.zoom,18):4);
 const E='https://server.arcgisonline.com/ArcGIS/rest/services/';
 L.tileLayer(E+'World_Imagery/MapServer/tile/{z}/{y}/{x}',{maxZoom:19,attribution:'Imagery: Esri, Vantor, Earthstar Geographics'}).addTo(m);
 L.tileLayer(E+'Reference/World_Transportation/MapServer/tile/{z}/{y}/{x}',{maxZoom:19}).addTo(m);
 L.tileLayer(E+'Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}',{maxZoom:19}).addTo(m);
 let mk=null,pt=null;const go=document.getElementById('pickgo'),ll=document.getElementById('pickll');
 m.on('click',e=>{pt=e.latlng;if(mk)mk.setLatLng(pt);else mk=L.circleMarker(pt,{radius:8,color:'#fff',weight:2,fillColor:'#d6262a',fillOpacity:1}).addTo(m);
  ll.textContent=pt.lat.toFixed(5)+', '+pt.lng.toFixed(5);go.disabled=false});
 go.onclick=()=>{if(!pt)return;track('map_pick');f.query.value=pt.lat.toFixed(6)+', '+pt.lng.toFixed(6);f.requestSubmit()};
 setTimeout(()=>m.invalidateSize(),50)}
let RUN_STATE='';
function track(name,extra){const data={state:RUN_STATE,...(extra||{})};
 try{window.va&&window.va('event',{name,data})}catch(e){}
 try{const b=JSON.stringify({e:name,...data});navigator.sendBeacon?navigator.sendBeacon('/api/event',new Blob([b],{type:'application/json'})):fetch('/api/event',{method:'POST',headers:{'Content-Type':'application/json'},body:b,keepalive:true})}catch(e){}}
document.addEventListener('click',e=>{const a=e.target.closest('[data-ev]');if(a)track(a.dataset.ev)},true);
const PRO=__PRO__;
const cap=s=>s.charAt(0).toUpperCase()+s.slice(1);
function wireDl(){const a=out.querySelector('[data-ev=download_zip]'),w=document.getElementById('dlwarn'),go=document.getElementById('dlgo');if(!a||!w||!go)return;
 a.addEventListener('click',e=>{if(LS.get('sitekit-dlwarn'))return;e.preventDefault();e.stopImmediatePropagation();w.hidden=false;go.focus()},true);
 go.addEventListener('click',()=>{LS.set('sitekit-dlwarn','1');w.hidden=true})}
async function wireSave(j){const box=document.getElementById('savebox');if(!box||!j.run_id)return;
 if(j.kept==='saved'){box.innerHTML='<span class="ok">Saved to <a href="/plans">your plans</a>.</span>';return}
 if(j.kept==='full'){box.innerHTML='<span>You have '+esc(j.kept_cap||'')+' saved plans, the most your account keeps, so these files expire in 2 days. This plan stays in <a href="/plans">your plans</a> and you can build it again for free.'+(PRO_LIVE&&!VIA_AI&&!IS_PRO?' <a href="/pricing">Pro</a> keeps 500.':'')+'</span>';return}
 let me={};try{me=await (await fetch('/api/me')).json()}catch(e){return}
 if(!me.email&&!me.can_sign_up)return;
 const plan={run_id:j.run_id,title:j.title,files:j.files,state:j.state};
 box.innerHTML='<span>Download links expire in 2 days. Sign in to keep this plan.</span><button type="button" class="quiet" id="savebtn">Keep this plan</button>';
 document.getElementById('savebtn').onclick=async()=>{track('save_click');
  if(me.email){box.textContent='Saving…';
   const r=await fetch('/api/plans',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(plan)});const k=await r.json().catch(()=>({}));
   box.innerHTML=r.ok?'<span class="ok">Saved.</span> <a href="/plans">Your plans</a>':'<span class="err">'+esc(k.error||'Couldn\\'t save.')+'</span>';return}
  box.innerHTML='<form id="sf" class="savef"><input type="email" name="email" required maxlength="254" placeholder="Your email" aria-label="Email"><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><button>Email me a link</button><label class="check fine news"><input type="checkbox" name="news" checked> Email me occasional product news</label></form>'+
   '<span class="fine" id="sfmsg">Click the link in the email and this plan is saved. No password.</span>';
  const sf=document.getElementById('sf');sf.email.focus();
  sf.onsubmit=async e=>{e.preventDefault();const m=document.getElementById('sfmsg');
   const r=await fetch('/api/auth/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:sf.email.value,website:sf.website.value,news:!!(sf.news&&sf.news.checked),save:plan})});
   const k=await r.json().catch(()=>({}));
   if(r.ok){track('save_link_sent');sf.hidden=true;m.className='fine ok';m.innerHTML='Check your email for the sign-in link. It works for 30 minutes.'+(k.dev_link?' <a href="'+esc(k.dev_link)+'">Dev: open link</a> (code '+esc(k.dev_code)+')':'');window.bsCode&&bsCode(m,sf.email.value,{save:plan})}
   else{m.className='fine err';m.textContent=k.error||'Something went wrong.'}};};}
function zoningBox(z){if(!z||!(z.details||[]).length)return '';
 const zs=z.details.map(d=>'<div class="zone"><div><span class="zt">'+esc(d.zone)+' '+esc(d.name||'')+'</span> <span class="zj">· '+esc(d.jurisdiction)+
  (d.share?' · '+Math.round(d.share*100)+'% of parcel':'')+(d.at_point?' · at the address point':'')+'</span></div>'+
  (d.facts.length?'<ul>'+d.facts.map(f=>'<li>'+esc(cap(f))+'</li>').join('')+'</ul>':'<p class="note">No rule sheet for this district yet.</p>')+
  (d.source?'<p class="src">'+esc(d.source)+' Base district only; overlays and recent amendments can change these. Confirm with the jurisdiction.</p>':'')+'</div>').join('');
 return '<details class="more zrules"><summary>Zoning rules: '+esc(z.details.map(d=>d.zone).join(', '))+'</summary>'+zs+'</details>';}
const NEXT=[["zoning","Zoning test fit (setbacks, max units, parking layout)"],["county","Parcel lines for my county"],["batch","Run many sites at once"],
 ["titleblock","My firm's title block and CAD standards"],["massing","3D building massing for SketchUp"],["other","Something else"]];
const ASK={zoning:"Which city or county?",county:"Which county and state?",batch:"Roughly how many sites, how often?",titleblock:"Anything specific? (optional)",massing:"What would you use it for? (optional)",other:"What should it do?"};
function nextRow(z){const covered=z&&(z.details||[]).some(d=>d.facts.length);
 return '<div class="vote" id="next"><b>What features should we add next?</b><div class="chips">'+
 NEXT.filter(([k])=>!(covered&&k==='zoning')).map(([k,l])=>'<button type="button" class="chip" data-k="'+k+'">'+esc(l)+'</button>').join('')+'</div>'+
 '<form class="nextdetail" id="nextdetail" hidden><input name="detail" maxlength="300" aria-label="Detail"><input name="email" type="email" maxlength="254" placeholder="Email me when it ships (optional)" aria-label="Email me when it ships (optional)"><button>Send</button></form><span class="fine" id="nextmsg"></span></div>';}
function wireNext(state){const box=document.getElementById('next');if(!box)return;let cur=null,vid=null;
 const send=(choice,detail,email)=>fetch('/api/interest',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({choice,detail,email:email||'',state,vote_id:vid})});
 box.querySelectorAll('.chip').forEach(b=>b.onclick=()=>{cur=b.dataset.k;vid=Math.random().toString(36).slice(2,12);
  b.classList.add('on');send(cur,'');track('vote',{choice:cur});const f=document.getElementById('nextdetail');f.hidden=false;f.detail.value='';f.detail.placeholder=ASK[cur];f.detail.focus();
  const m=document.getElementById('nextmsg');m.textContent='Thanks, counted. Add a detail if you like.';m.className='fine ok';});
 document.getElementById('nextdetail').onsubmit=async e=>{e.preventDefault();const v=e.target.detail.value.trim(),em=e.target.email.value.trim();if((!v&&!em)||!cur)return;
  const r=await send(cur,v,em);const k=await r.json().catch(()=>({}));const m=document.getElementById('nextmsg');
  if(!r.ok){m.textContent=k.error||'Something went wrong.';m.className='fine err';return}
  if(em)track('vote_email',{choice:cur});e.target.hidden=true;m.className='fine ok';m.textContent=em?'Got it. I’ll email you when it ships.':'Got it, thanks.';};}
const PRELOAD=__PRELOAD__;let REBUILD='';
const planbar=document.getElementById('planbar'),newplan=document.getElementById('newplan'),mine=document.getElementById('mine');
function planView(){if(newplan)newplan.hidden=true;if(mine)mine.hidden=true;if(planbar)planbar.hidden=false}
function rememberGuest(j){try{const a=JSON.parse(LS.get('bs-recent')||'[]').filter(x=>x.run_id!==j.run_id);a.unshift({run_id:j.run_id,title:j.title||'Site plan',at:Date.now()});LS.set('bs-recent',JSON.stringify(a.slice(0,20)))}catch(e){}}
function onDone(j){if(!j.kept)rememberGuest(j);try{history.replaceState(null,'','/plans/'+j.run_id+(VIA_AI?'?via=ai':''))}catch(e){}planView();document.title=(j.title||'Base plan')+' · Basesheet'}
{const pq=new URLSearchParams(location.search).get('q');if(pq&&!PRELOAD){f.query.value=pq.slice(0,300);f.query.focus();try{history.replaceState(null,'',location.pathname)}catch(e){}}}  // from a /zoning/<place> search box
let PENDING=null;try{PENDING=JSON.parse(sessionStorage.getItem('bs-go')||'null');sessionStorage.removeItem('bs-go')}catch(e){}  // from the home page form or "Build it again"
if(PRELOAD){planView();
 if(PRELOAD.expired){out.innerHTML='<div class="result"><p class="errline"><b>This base plan\\'s files have expired.</b> Files are kept for 2 days'+(PRELOAD.rebuild?'. It\\'s in your plans, so building it again doesn\\'t use up a plan':'')+'.</p>'+
  (PRELOAD.query?'<p><button type="button" id="again">Build it again</button></p>':'<p><a href="/plans">Start a new plan</a></p>')+'</div>';
  const ag=document.getElementById('again');if(ag)ag.onclick=()=>{try{sessionStorage.setItem('bs-go',JSON.stringify({q:PRELOAD.query,rebuild:PRELOAD.rebuild||''}))}catch(e){}location.href='/plans'}}
 else render(PRELOAD)}
else if(PENDING&&PENDING.q){f.query.value=String(PENDING.q).slice(0,300);REBUILD=PENDING.rebuild||'';setTimeout(()=>f.requestSubmit(),0)}
else if(new URLSearchParams(location.search).has('new'))f.query.focus();
</script>"""


def _tool_script(needs_code: bool, preload: dict | None) -> str:
    return TOOL_JS.replace("__TERMS_VERSION__", GATE_VERSION).replace("__PRELOAD__", json.dumps(preload).replace("</", "<\\/") if preload else "null").replace("__NEEDS_CODE__", "true" if needs_code else "false").replace("__TESTFIT__", "true" if testfit_available() else "false").replace("__TIP_URL__", escape(tip_url())).replace("__PRO__", "true" if FIRMS_PAGE else "false").replace("__PROLIVE__", "true" if pro_live() else "false").replace("__REPO__", REPO_URL).replace("__QUOTA__", "true" if os.environ.get("FREE_PLANS_PER_MONTH", "0") not in ("", "0") else "false")


def _feedback_block() -> str:
    actions = ['<button type="button" class="linkbtn" id="fbtoggle" aria-expanded="false" aria-controls="fb">Send feedback</button>']
    if FIRMS_PAGE:
        actions.append(firms_link())
    if tip_url():
        actions.append(f'<a href="{escape(tip_url())}" target="_blank" rel="noopener" data-ev="tip_click">Chip in for hosting</a>')
    sep = ' <span class="sep" aria-hidden="true">·</span> '
    return f"""<div class="afterblock">
<p class="actions">{sep.join(actions)}</p>
<form id="fb" hidden>
<textarea name="message" required maxlength="4000" placeholder="What worked, what didn't, what should come next?" aria-label="Feedback"></textarea>
<div class="inline"><input name="email" type="email" maxlength="254" placeholder="Email, if you'd like a reply" aria-label="Email (optional)"><button>Send</button></div>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<span class="fine" id="fbmsg"></span>
</form>
</div>"""


FB_JS = """<script>
{const fbt=document.getElementById('fbtoggle'),fb=document.getElementById('fb');
if(fbt&&fb){fbt.onclick=()=>{fb.hidden=!fb.hidden;fbt.setAttribute('aria-expanded',!fb.hidden);if(!fb.hidden)fb.message.focus()};
 fb.onsubmit=async e=>{e.preventDefault();const d=Object.fromEntries(new FormData(fb)),q=document.querySelector('input[name=query]');d.query=q?q.value:'';
  const r=await fetch('/api/feedback',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});const j=await r.json().catch(()=>({}));
  const m=document.getElementById('fbmsg');m.textContent=r.ok?'Thanks, got it.':(j.error||'Something went wrong.');m.className=r.ok?'fine ok':'fine err';if(r.ok)fb.reset()}}}
</script>"""


def index(parcel_states: list[str], needs_code: bool, preload: dict | None = None) -> str:
    """The public home page. Its form hands the address to the app at /plans, where the plan is built."""
    s = _samples()
    example_caption = (f'<a href="{escape(s["pdf"])}" target="_blank" rel="noopener">Example · Olympia, WA ↗</a>' if s else "Example · Olympia, WA")
    from .parcel import county_sources

    n = len(parcel_states)
    _cs = county_sources()
    county_txt = f" + {sum(len(v) for v in _cs.values())} counties in {len(_cs)} more" if _cs else ""
    body = f"""
<section class="hero"><div class="hl">
<div class="mono tag">Sheet 01 · Site base map</div>
<h1>Site context from any US address</h1>
<p class="lede">{_hero_lede()}</p>
<form id="hf" class="search" action="/plans" method="get">
<input name="q" placeholder="Street address, parcel number or coordinates" required autofocus aria-label="Street address, parcel number or coordinates" autocomplete="street-address">
<button>Build base plan</button>
</form>
<div class="formats mono" aria-label="Opens in"><span><b>AutoCAD</b>DXF</span><span><b>SketchUp</b>SKP</span><span><b>Civil 3D</b>LandXML</span><span><b>GIS</b>GeoJSON · TIF</span><span><b>PDF</b>Summary</span></div>
</div>
<figure><img src="/static/hero.jpg" width="1000" height="714" alt="Example base plan: a waterfront lot in Olympia, WA, with parcel line, contours, floodplain and wetlands" fetchpriority="high">
<span class="callout mono k1">Parcel 1.09 ac</span><span class="callout mono k2">Zone UW · Olympia</span><span class="callout mono k3">Elev 7–64 ft · slope 6.4%</span>
<figcaption class="mono">{example_caption}</figcaption></figure>
</section>

<div class="sheetbelow">
<div class="strip">
<div><span class="mono tag">Terrain</span><b>USGS 3DEP LiDAR</b><p>Elevation, contours at 1, 2 or 5 ft, slope</p></div>
<div><span class="mono tag">Hazards</span><b>FEMA + USFWS</b><p>Flood zones and mapped wetlands</p></div>
<div><span class="mono tag">Parcels</span><b>County assessors</b><p>Lines, parcel numbers, neighbors in {n} states{county_txt}</p></div>
<div><span class="mono tag">Zoning</span><b>{_zoning_strip()}</b><p>District and rules where covered</p><p class="mono striplink"><a href="/sources">Accuracy and sources →</a></p></div>
</div>
{_chatgpt_card()}
<section class="sheetsec" id="how"><div class="no mono"><b>02</b>How it works</div><div class="body"><div class="steps">
<div><div class="mono tag">A</div><h3>Enter an address</h3><p>Or a parcel number or coordinates. Combine up to five parcels into one site.</p></div>
<div><div class="mono tag">B</div><h3>We assemble the site</h3><p>Every layer clipped to your site, in State Plane coordinates, on standard CAD layers or your own.</p></div>
<div><div class="mono tag">C</div><h3>Download and draw</h3><p>DXF, SketchUp terrain, Civil 3D LandXML, GIS layers and a PDF summary sheet. Or ask for one with the <a href="https://chatgpt.com/plugins/plugin_asdk_app_6ae518a276648191910764059523510b" data-ev="chatgpt_app">Basesheet app in ChatGPT</a>, or <a href="/guides/use-in-chatgpt-and-claude" data-ev="ai_setup">in Claude</a>.</p></div>
</div></div></section>
<section class="sheetsec"><div class="no mono"><b>03</b>What you get</div><div class="body"><div class="outs">
<figure><img src="/static/out-sheet.jpg" width="900" height="582" loading="lazy" alt="PDF summary sheet for the Olympia example, with an office title block"><figcaption><b>PDF sheets</b>Map, legend, sources and your title block (Pro)</figcaption></figure>
<figure><img src="/static/out-cad.jpg" width="900" height="685" loading="lazy" alt="The DXF drawing open in CAD, with parcel, contour, flood and wetland layers"><figcaption><b>DXF for CAD</b>Every feature on its own layer, in State Plane</figcaption></figure>
<figure><img src="/static/out-terrain.jpg" width="700" height="322" loading="lazy" alt="The 3D terrain with aerial imagery draped over it"><figcaption><b>3D terrain</b>For SketchUp and Civil 3D, with the aerial draped</figcaption></figure>
</div></div></section>
{_plans_section()}
</div>
{_feedback_block()}
"""
    script = """<script>
{const hf=document.getElementById('hf');
 const legacy=new URLSearchParams(location.search).get('q');if(legacy)hf.q.value=legacy.slice(0,300);
 hf.onsubmit=e=>{const q=hf.q.value.trim();if(!q)return;try{sessionStorage.setItem('bs-go',JSON.stringify({q:q}));e.preventDefault();location.href='/plans'}catch(err){}}}
</script>""" + FB_JS
    app_ld = {
        "@context": "https://schema.org", "@type": "WebApplication", "name": "Basesheet",
        "url": SITE_URL or "/", "applicationCategory": "DesignApplication", "operatingSystem": "Web browser",
        "description": DEFAULT_DESCRIPTION, "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "featureList": ["Parcel lines from statewide and county parcel data", "LiDAR contours and slope analysis",
                        "NRCS soils, FEMA flood zones and NWI wetlands", "Road centerlines, adjacent parcels and approximate right-of-way",
                        "DXF for AutoCAD, COLLADA terrain for SketchUp, LandXML for Civil 3D, GeoJSON and GeoTIFF for GIS, KML, PDF",
                        "Multi-parcel sites and custom CAD layer names"],
        "author": {"@type": "Person", "name": "Hunter Hillman"},
        "license": "https://opensource.org/licenses/MIT", "sameAs": [REPO_URL, CHATGPT_APP_URL],
    }
    return layout("Basesheet: free site context from any US address (DXF, SketchUp, Civil 3D, GIS)", "/", body, script,
                  jsonld=[app_ld, {"@context": "https://schema.org", "@type": "WebSite", "name": "Basesheet", "url": SITE_URL or "/"}])


APP_LIST_JS = """<script>
{const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const list=document.getElementById('plist'),msg=document.getElementById('pmsg'),sb=document.getElementById('signbox'),lede=document.getElementById('mlede');
const q=new URLSearchParams(location.search);
if(q.get('saved')==='1')msg.innerHTML='<span class="ok">Signed in. That plan is in your plans.</span>';
if(q.get('saved')==='0')msg.innerHTML='<span class="err">Signed in, but that plan couldn\\'t be kept. Its files may have expired; build it again.</span>';
if(q.get('link')==='expired')msg.innerHTML='<span class="err">That sign-in link has expired. Enter your email for a new one.</span>';
if(q.get('link')==='bad')msg.innerHTML='<span class="err">That sign-in link didn\\'t work. Enter your email for a new one.</span>';
const DAY=864e5,fmt=t=>new Date(t).toLocaleDateString(undefined,{month:'short',day:'numeric',year:'numeric'});
function again(qy,rb){try{sessionStorage.setItem('bs-go',JSON.stringify({q:qy,rebuild:rb||''}))}catch(e){}location.href='/plans'}
function row(p){const files=p.files||{},meta=files.meta||{},at=Date.parse(p.saved_at||'')||0,temp=!!files.temp,gone=temp&&Date.now()-at>2*DAY;
 const open=!gone&&(files.result||temp);
 const title=open?'<a class="t" href="/plans/'+esc(p.run_id)+'">'+esc(p.title)+'</a>':'<span class="t">'+esc(p.title)+'</span>';
 const status=gone?'Files expired':temp?'Files expire '+fmt(at+2*DAY):'Saved';
 const acts=(gone?(meta.query?'<button type="button" class="again" data-q="'+esc(meta.query)+'" data-r="'+esc(p.run_id)+'">Build again</button>':''):
  (files.zip?'<a href="'+esc(files.zip)+'">Download files (.zip)</a>':'')+(files.pdf?'<a href="'+esc(files.pdf)+'" target="_blank" rel="noopener">Open PDF</a>':''))+
  '<button type="button" class="del">Delete</button>';
 return '<div class="plan" data-id="'+esc(p.id)+'">'+title+'<span class="note">'+esc(fmt(at))+(p.state?' · '+esc(p.state):'')+' · '+status+'</span><span class="acts">'+acts+'</span></div>'}
function guest(canSign){let a=[];try{a=JSON.parse(localStorage.getItem('bs-recent')||'[]').filter(x=>Date.now()-x.at<2*DAY)}catch(e){}
 lede.textContent=a.length?'Plans built in this browser in the last 2 days. Sign in to keep them for good.':'Plans you build show up here.';
 list.innerHTML=a.map(x=>'<div class="plan"><a class="t" href="/plans/'+esc(x.run_id)+'">'+esc(x.title)+'</a><span class="note">'+esc(fmt(x.at))+' · Files expire '+esc(fmt(x.at+2*DAY))+'</span></div>').join('');
 if(!canSign)return;
 sb.innerHTML='<form id="signin" class="savef"><input type="email" name="email" required maxlength="254" placeholder="Your email" aria-label="Email"><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><button>Email me a sign-in link</button><label class="check fine news"><input type="checkbox" name="news" checked> Email me occasional product news</label></form>';
 const si=document.getElementById('signin');
 si.onsubmit=async e=>{e.preventDefault();
  const r=await fetch('/api/auth/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:si.email.value,website:si.website.value,news:!!(si.news&&si.news.checked)})});
  const k=await r.json().catch(()=>({}));
  if(r.ok){si.hidden=true;msg.innerHTML='<span class="ok">Check your email for the sign-in link. It works for 30 minutes.</span>'+(k.dev_link?' <a href="'+esc(k.dev_link)+'">Dev: open link</a> (code '+esc(k.dev_code)+')':'');window.bsCode&&bsCode(msg,si.email.value,{back:'/plans'})}
  else msg.innerHTML='<span class="err">'+esc(k.error||'Something went wrong.')+'</span>'}}
async function load(){const me=await (await fetch('/api/me')).json().catch(()=>({}));
 if(!me.email)return guest(me.can_sign_up);
 const r=await fetch('/api/plans');const d=await r.json().catch(()=>({plans:[]}));const ps=d.plans||[];
 lede.textContent=ps.length?'':'No plans yet.';lede.hidden=!!ps.length;
 list.innerHTML=ps.map(row).join('');
 list.querySelectorAll('.again').forEach(b=>b.onclick=()=>again(b.dataset.q,b.dataset.r));
 list.querySelectorAll('.del').forEach(b=>b.onclick=async()=>{
  if(!b.classList.contains('really')){b.classList.add('really');b.textContent='Delete for good?';setTimeout(()=>{b.classList.remove('really');b.textContent='Delete'},4000);return}
  const el=b.closest('.plan');b.textContent='Deleting…';
  const r=await fetch('/api/plans/'+encodeURIComponent(el.dataset.id),{method:'DELETE'});
  if(r.ok)el.remove();else b.textContent='Couldn\\'t delete'})}
if(list)load()}
</script>"""


def app_plans(parcel_states: list[str], needs_code: bool, preload: dict | None = None) -> str:
    """The app: /plans (a new plan, and your plans) and /plans/<run_id> (one plan)."""
    view = bool(preload)
    hide = " hidden" if view else ""
    body = f"""<div class="app">
<div id="planbar" class="planbar"{"" if view else " hidden"}><a href="/plans">← Your plans</a><a class="pbtn" href="/plans?new">New plan</a></div>
<section id="newplan" class="appsec"{hide}><h1>New base plan</h1>
{_tool_form(parcel_states)}</section>
<div id="out" class="appout"></div>
<section id="mine" class="appsec"{hide}><h2>Your plans</h2><p class="note" id="mlede"></p><div id="pmsg" class="note" aria-live="polite"></div>
<div id="plist"></div><div id="signbox"></div></section>
</div>
{"" if view else _feedback_block()}"""
    title = (f"{preload.get('title') or 'Base plan'} · Basesheet" if view and not preload.get("expired") else
             "Base plan · Basesheet" if view else "Your plans · Basesheet")
    return layout(title, "/plans", body, _tool_script(needs_code, preload) + APP_LIST_JS + FB_JS, app="plans",
                  description="Build a base plan from any US address, and see the plans you've built.")



TF_SECTION_HTML = """<h2>Experimental: apartment test fit</h2>
<p>For parcels in Thurston County, WA (Olympia, Lacey, Tumwater and surrounding areas), an experimental mode looks up the zoning, removes setbacks
and buffers, and proposes walk-up apartment and parking layouts that meet the district's density, parking, coverage and height rules. Its rule
sheets are AI-extracted from the codes and not yet reviewed, so it's off by default.</p>
"""


def faq_items() -> list[tuple[str, str]]:
    """Visible FAQ on the About page; the FAQPage JSON-LD is built from the same list."""
    from .parcel import all_sources, county_sources

    n = len(all_sources())
    counties = sum(len(v) for v in county_sources().values())
    cstates = len(county_sources())
    return [
        ("How do I get a base plan for a property?",
         "Type the street address (or a parcel number and state) on the home page and select Build base plan. In about 15 to 30 "
         "seconds you get a zip with CAD, 3D, GIS and PDF files for the parcel plus a buffer around it (100 ft by default)."),
        ("What files do I get?",
         "A DXF in State Plane feet for AutoCAD and Civil 3D, a copy moved near 0,0 for SketchUp, textured 3D terrain (COLLADA "
         "and OBJ), a LandXML surface, GeoJSON layers and a GeoTIFF elevation model for GIS, a KML for Google Earth, and a PDF "
         "with scaled sheets and plain-language findings about floodplain, wetlands, steep slopes and soils."),
        ("Where does the data come from?",
         "Public sources, queried live for each site: USGS 3DEP LiDAR for topography, USDA NRCS SSURGO for soils, the FEMA "
         "National Flood Hazard Layer, the USFWS National Wetlands Inventory, Census TIGER roads, Esri World Imagery, and "
         f"free statewide or county parcel layers. Every download includes a provenance file with each layer's source, date and resolution."),
        ("Is this a survey?",
         "No. It's planning-level data for early site work. Parcel lines are assessor tax lines, often 5 to 50 ft from the legal "
         "boundary, and wetlands and flood zones are screening maps. Use a licensed land surveyor and the appropriate specialists "
         "before design decisions that depend on exact boundaries or conditions."),
        ("Why doesn't it show property lines in California?", NO_BOUNDARY_STATES["CA"]),
        ("Can I use it for a permit application?",
         "No. Basesheet doesn't make site plans for permits, and its files are marked not for permit submission. Where a permit "
         "needs a site plan, use a survey or a plan from the licensed professional your jurisdiction requires. Basesheet is for "
         "early design, feasibility and context before that work."),
        ("Which states have parcel lines?",
         f"{n} states publish a free statewide parcel layer it can use. In {cstates} more states it uses county layers: "
         f"{counties} counties so far, mostly the larger metro areas. Elsewhere the plan is drawn around the address without a "
         "parcel line; everything else still works. The coverage table above lists each state and county."),
        ("How accurate are the contours?",
         "They come from the best USGS 3DEP elevation data at the site: usually 1 m LiDAR, sometimes older 3 m LiDAR or a 10 m "
         "model where there's no LiDAR. The tool raises the contour interval to what the data supports (5 ft at 10 m) and says so."),
        ("Can I use it with SketchUp?",
         "Yes. In SketchUp, use File, Import, choose COLLADA (.dae) and pick terrain.dae for textured 3D ground with the parcel "
         "line on it and the existing buildings as simple 3D blocks (plus the zoning envelope where zoning rules exist). "
         "site-local.dxf has the linework in the same coordinates for SketchUp Pro."),
        ("Does it cost anything? Is it open source?",
         "It's free with no account. The base plan code and parcel source list are open source under the MIT license on GitHub."),
    ]


def faq_jsonld() -> dict:
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq_items()]}


def _about_zoning() -> str:
    z = zoning_counts()
    if not z:
        return ""
    return (f'<p class="note"><b>Zoning:</b> the zoning district for addresses in {z["jurisdictions"]} cities and counties across {z["states"]} states, '
            f'from each jurisdiction\'s own zoning map, with a rule summary (setbacks, height, density, parking) in {z["with_rules"]} of them. '
            f'Rule sheets cite the code and are marked draft until checked by a professional. <a href="/zoning">Full list</a>.</p>')


def about(parcel_states: list[str]) -> str:
    from .parcel import all_sources
    from .plugins import testfit_available

    TF_SECTION = TF_SECTION_HTML if testfit_available() else ""
    TF_EXCEPT = " (except the experimental Thurston County, WA test fit)" if testfit_available() else ""

    src = all_sources()
    rows = "".join(
        f"<tr><td>{escape(STATES.get(k, k))}</td><td>{escape(src[k].coverage or 'Statewide')}</td><td>{escape(src[k].vintage or '')}</td></tr>"
        for k in sorted(src, key=lambda k: STATES.get(k, k)))
    from .parcel import county_sources

    csrc = county_sources()
    rows += "".join(
        f"<tr><td>{escape(STATES.get(k, k))} (by county)</td><td>{escape(', '.join(sorted(s.county for s in v.values())))}</td><td>Varies by county</td></tr>"
        for k, v in sorted(csrc.items(), key=lambda kv: STATES.get(kv[0], kv[0])))
    missing = [STATES[k] for k in sorted(STATES, key=lambda k: STATES[k]) if k not in src and k not in csrc]
    body = f"""
<h1>About & coverage</h1>
<p class="sub">Basesheet turns an address into the first sheet of a site design: what's on the ground, what's regulated, and where the
data came from. It's built for landscape architects, civil engineers, architects and developers doing early site work.</p>

<h2>What you get</h2>
<ul>
<li><b>Base plan</b> in State Plane feet: parcel line, neighboring parcels (ID, and owner and deed/plat reference where the county publishes them), road centerlines and names, approximate right-of-way, existing building footprints, contours (LiDAR where available), slope bands, soils, FEMA flood zones, NWI wetlands, aerial underlay.</li>
<li><b>3D massing:</b> existing buildings as flat-roofed blocks at estimated heights, sitting on the LiDAR terrain, in the SketchUp, OBJ, DXF and KML files. Where zoning rules exist (Thurston County, WA so far), the zoning envelope too: the buildable area after setbacks, up to the height limit.</li>
<li><b>Files:</b> DXF (true coordinates, and a copy moved near 0,0 for SketchUp), textured 3D terrain (COLLADA for SketchUp, OBJ for Rhino/Blender), LandXML surface for Civil 3D, GeoJSON layers and a GeoTIFF elevation model for GIS, KML for Google Earth.</li>
<li><b>PDF summary:</b> scaled sheets with north arrow, scale bar and legend, plus a findings sheet that flags floodplain, wetlands, steep slopes and problem soils in plain language.</li>
<li><b>Provenance log:</b> every layer's source, date, resolution and known limits. Layers that fail to load are marked as missing, never silently dropped.</li>
</ul>

<h2>What it isn't</h2>
<ul>
<li>Not a survey. Parcel lines are assessor tax lines, typically 5-50 ft from the legal boundary.</li>
<li>No zoning, setbacks, easements, utilities or local critical-area maps{TF_EXCEPT}. Right-of-way is approximated from the gaps between tax parcels, not taken from recorded plats.</li>
<li>Not a wetland delineation, geotechnical report or flood determination.</li>
</ul>
<p class="note">{escape(DISCLAIMER)}</p>

<h2>Open source</h2>
<p>The core tool and the parcel source list are open source (MIT), so you can always run your own copy with no limits. They're at
<a href="https://github.com/hthillman/site-base-plan">github.com/hthillman/site-base-plan</a>. If your county publishes parcels
and isn't covered, you can add it: it's one small file. See the contributing guide there.</p>

<h2 id="assistants">Use it from ChatGPT or Claude</h2>
<p>Basesheet is also an MCP server, so AI assistants can build a base plan for you in the chat and hand you the link to the files.
The server address is <code>{SITE_URL or ""}/mcp</code>.</p>
<ul>
<li><b>Claude:</b> Settings → Connectors → Add custom connector, and paste the address. Then ask something like "Build a base plan for 123 Main St, Springfield, IL".</li>
<li><b>ChatGPT:</b> add the <a href="https://chatgpt.com/plugins/plugin_asdk_app_6ae518a276648191910764059523510b" data-ev="chatgpt_app">Basesheet app</a> from ChatGPT's app directory.</li>
<li><b>Other MCP clients</b> (Cursor, VS Code and others): add it as a remote MCP server over HTTP. No sign-in or key needed.</li>
</ul>
<p><a href="/guides/use-in-chatgpt-and-claude">Step-by-step setup and example questions</a>.</p>

<h2 id="coverage">Coverage</h2>
<p>Topography, soils, flood zones, wetlands and imagery cover all 50 states. Parcel lines come from free statewide parcel layers, which
{len(src)} states publish:</p>
<div class="tablewrap"><table><tr><th>State</th><th>Parcel coverage</th><th>Data date</th></tr>{rows}</table></div>
<p class="note">No free statewide parcel layer yet (the plan is drawn around the address instead): {escape(", ".join(missing))}.</p>
<p class="note"><b>Elevation:</b> USGS 3DEP. Most of the country has 1 m LiDAR; where it doesn't, the elevation model is 3-10 m and the tool raises the
contour interval to what the data supports (5 ft at 10 m) and says so.</p>
{_about_zoning()}

{TF_SECTION}

{f'<h2 id="contact">Contact</h2><p>Questions, a bug, or a county whose parcels you want added: email {CONTACT_HTML}, or use Send feedback on the home page.</p>' if CONTACT_HTML else ''}
<h2 id="faq">Common questions</h2>
{"".join(f'<h3>{escape(q)}</h3><p>{escape(ans)}</p>' for q, ans in faq_items())}
"""
    return layout("About, coverage and FAQ · Basesheet", "/about", body,
                  description="What Basesheet makes, what it isn't, which states have parcel lines, and answers to common questions about data sources, accuracy and file formats.",
                  jsonld=[faq_jsonld()])


def sources() -> str:
    from .guides import state_slug
    from .parcel import all_sources

    national = [
        ("Topography", "USGS 3D Elevation Program (3DEP)", "Public domain (USGS)"),
        ("Soils", "USDA NRCS SSURGO via Soil Data Access", "Public domain (USDA)"),
        ("Flood zones", "FEMA National Flood Hazard Layer", "Public domain (FEMA)"),
        ("Wetlands", "U.S. Fish & Wildlife Service National Wetlands Inventory", "Public domain (USFWS)"),
        ("Road centerlines and names", "U.S. Census Bureau TIGER/Line via TIGERweb", "Public domain (U.S. Census Bureau)"),
        ("Topography backup (when 3DEP doesn't answer)", "AWS Terrain Tiles (Mapzen terrarium), built mostly from USGS NED", "Public; credit Mapzen and USGS"),
        ("Building outlines", "County and city planimetric layers where published (list on each state page); elsewhere Microsoft US Building Footprints, via Esri", "Per publisher; Microsoft data under ODbL 1.0"),
        ("Building heights", "FEMA / Oak Ridge National Laboratory USA Structures, via Esri, where the local layer has none", "CC BY 4.0; credit FEMA, ORNL, Esri"),
        ("Aerial imagery", "Esri World Imagery (Vantor/Maxar, Earthstar Geographics, local contributors); USDA NAIP fallback",
         "Source: Esri, Vantor, Earthstar Geographics, and the GIS User Community. NAIP: public domain (USDA)"),
        ("Geocoding", "Esri World Geocoder, U.S. Census Geocoder, OpenStreetMap Nominatim", "Esri terms; Census public domain; © OpenStreetMap contributors (ODbL)"),
        ("State Plane zones", "NOAA NGS State Plane Coordinate System of 1983 (zone boundaries via Esri)", "Public domain (NOAA)"),
    ]
    nrows = "".join(f"<tr><td>{escape(a)}</td><td>{escape(b)}</td><td>{escape(c)}</td></tr>" for a, b, c in national)
    from .parcel import county_sources

    crows = "".join(f'<tr><td><a href="/parcels/{state_slug(k)}">{escape(STATES.get(k, k))}</a></td><td>{len(v)}: {escape(", ".join(sorted(c.county for c in v.values())))}</td></tr>'
                    for k, v in sorted(county_sources().items(), key=lambda kv: STATES.get(kv[0], kv[0])))
    from .footprints import all_sources as building_sources

    brows = "".join(
        f"<tr><td>{escape(STATES.get(st, st) + (', ' + b.county if b.county else ' (statewide)'))}</td><td>{escape(b.publisher or b.name)}</td>"
        f"<td>{escape(b.method or '')}</td><td>{'From the layer' if (b.height_field or b.top_elev_field) else ('From stories' if b.stories_field else 'Matched from USA Structures')}</td></tr>"
        for st, b in sorted(building_sources(), key=lambda x: (STATES.get(x[0], x[0]), x[1].county)))
    src = all_sources()
    prows = "".join(
        f'<tr><td><a href="/parcels/{state_slug(k)}">{escape(STATES.get(k, k))}</a></td><td>{escape(s.publisher or s.name)}</td>' f"<td>{escape(s.coverage)}</td>"
        f"<td>{escape(s.terms)}</td><td>{escape(str((s.verified or {}).get('date', '')))}</td></tr>"
        for k, s in sorted(src.items(), key=lambda kv: STATES.get(kv[0], kv[0])))
    body = f"""
<h1>Data sources & credits</h1>
<p class="sub">Everything comes from public services, queried live for each site. Each output's provenance log records exactly which
services answered, when, and with what resolution and date.</p>
<h2>National layers</h2>
<div class="tablewrap"><table><tr><th>Layer</th><th>Source</th><th>Terms / credit</th></tr>{nrows}</table></div>
<h2>Statewide parcel layers</h2>
<div class="tablewrap"><table><tr><th>State</th><th>Publisher</th><th>Coverage</th><th>Terms</th><th>Last verified</th></tr>{prows}</table></div>
<h2>Building outlines</h2>
<p>Where a county, city or state publishes surveyed or LiDAR-derived building outlines, Basesheet uses them. Everywhere else it uses
Microsoft's machine-traced footprints, with heights from FEMA USA Structures. These are the local layers in use now:</p>
<div class="tablewrap"><table><tr><th>Where</th><th>Publisher</th><th>Method</th><th>Heights</th></tr>{brows}</table></div>
<h2>County parcel layers</h2>
<p>In states without a free statewide layer, Basesheet uses county layers. Each state page lists every county source, its terms and when it was last verified.</p>
<div class="tablewrap"><table><tr><th>State</th><th>Counties</th></tr>{crows}</table></div>
<p class="note">Parcel layers are assessor tax-parcel compilations, not legal boundaries. Where a publisher limits commercial use, the outputs say so.</p>
"""
    return layout("Data sources and credits · Basesheet", "/sources", body,
                  description="Every public data source behind Basesheet: USGS 3DEP LiDAR, NRCS SSURGO soils, FEMA flood zones, USFWS wetlands, Census TIGER roads, Esri imagery and statewide and county parcel layers, with terms.")


PRIVACY_UPDATED = "November 23, 2026"


def privacy() -> str:
    try:  # hosted site: the legal operator from the Terms; the open-source copy says who runs it generically
        from .terms import OPERATOR

        who = OPERATOR.split(",")[0] + ", LLC" if ", LLC" in OPERATOR else OPERATOR
    except ImportError:
        who = "the person who runs this site"
    contact = CONTACT_HTML or "the feedback form"
    body = f"""
<h1>Privacy policy</h1>
<p class="sub">Effective {PRIVACY_UPDATED}. Short version: nothing is sold, addresses aren't kept in usage records, and plan files
are deleted after two days unless you're signed in, when your plans are kept until you delete them.</p>
<p>Basesheet (basesheet.site) is run by {who} ("we"). This policy explains what we collect, why, who it's shared with, how long
it's kept, and the choices you have. Questions or requests: {contact}.</p>

<h2>What we collect</h2>
<ul>
<li><b>Addresses you enter.</b> The address, parcel number or coordinates of the property you're studying, used to build the plan.</li>
<li><b>Plan files.</b> The files a run produces, stored at an unlisted web link.</li>
<li><b>Usage records.</b> For each run: the state, county and city or township it was in, whether a parcel was found, whether we had
zoning for it, run time and which data sources failed. Never the address, coordinates or anything finer than the city or township.</li>
<li><b>A plan count in your browser.</b> Your browser keeps the number of plans you've made (in total and this month) and the date of
your first one, and sends just those numbers with each run. There's no ID; clearing site data resets it. Without an account, your
browser also keeps a list of the plans you built in the last 2 days (title and link) so you can find them again. It stays in your
browser and isn't sent to us.</li>
<li><b>A monthly plan count per connection.</b> To keep free use fair, plans made without an account are also counted on our side,
under a scrambled code made from your IP address and the month. The code can't be turned back into your IP address, and it
changes every month.</li>
<li><b>Clicks and votes.</b> Clicks on buttons like Download and Save, and "What should it do next?" votes, with the site's state and
anything you type in the box. Nothing that identifies you.</li>
<li><b>Account information</b>, if you sign in: your email address, the plans you build while signed in or save (address, options, files and date) and your monthly plan count.</li>
<li><b>Pro subscription</b>, if you subscribe: your subscription status and Stripe customer ID, and the date you accepted the Terms.
Stripe handles your card; we never see or store card numbers.</li>
<li><b>Office settings</b>, if you add them (Pro): firm name, address lines, "prepared by", logo and CAD layer names.</li>
<li><b>Things you send us:</b> feedback, firm details from the For firms page, and an email address if you leave one with a feature vote.</li>
<li><b>ChatGPT and Claude.</b> If you connect Basesheet to ChatGPT or Claude, the assistant gets a key that lets it build plans with your
account; they count toward your monthly plans. It can't see your saved plans. Without an account, ChatGPT sends an anonymous user ID,
which we keep only as a scrambled code to count plans per month.</li>
</ul>

<h2>How we use it</h2>
<ul>
<li>To build your plans and show you the results.</li>
<li>To run your account: sign-in links, saved plans, your monthly allowance and, for Pro, your subscription and office settings.</li>
<li>To see what's working and decide what to build next (usage records, clicks and votes).</li>
<li>To reply to you. Your email is used for sign-in links and occasional notes about your account (a welcome when you sign up,
problems with signing in, and billing if you subscribe).</li>
<li>Product news: if you have an account, we may email you occasionally (a few times a year) about new features, coverage and
pricing. Every one has an unsubscribe link, and you can turn it off in Settings any time.</li>
</ul>

<h2>Who it's shared with</h2>
<p>We don't sell personal information or share it for advertising. We use these service providers to run Basesheet, and they handle
data only to provide their service:</p>
<ul>
<li><b>Geocoding and public data:</b> Esri, the U.S. Census Bureau and OpenStreetMap see the address to find the location; public GIS
services (USGS, USDA, FEMA, USFWS, county and state parcel and zoning servers) see the area around it.</li>
<li><b>Vercel:</b> hosting, file storage and page-view analytics (Vercel Web Analytics, which doesn't use cookies or track you across sites).</li>
<li><b>Supabase:</b> accounts and saved-plan records.</li>
<li><b>Resend:</b> sending and forwarding email.</li>
<li><b>Stripe:</b> payments for Pro.</li>
<li><b>OpenAI and Anthropic:</b> if you use Basesheet inside ChatGPT or Claude, their own privacy policies cover your conversations there.</li>
</ul>
<p>We may also disclose information if the law requires it.</p>

<h2>Cookies and local storage</h2>
<p>If you sign in, a cookie keeps you signed in, and a second cookie holds a random device ID (nothing about you) that we use
only to count how many devices a Pro subscription is used from, since a subscription is for one person. Your browser's local storage holds the plan count above and settings you choose.
There are no advertising or cross-site tracking cookies.</p>

<h2>How long we keep it</h2>
<ul>
<li>Plan files: <b>2 days</b>, then deleted. Anyone you share a link with can open it in that time.</li>
<li>Plans you build while signed in, and plans you save: until you delete them. Past your account's limit (25 plans, or 500 with
Pro), a new plan's files are kept for 2 days, but the plan stays in your list so you can build it again.</li>
<li>Account information and office settings: until you ask us to delete your account.</li>
<li>Subscription and payment records: as long as needed for accounting and tax.</li>
<li>Feedback, firm details and vote emails: until you ask us to delete them.</li>
<li>Usage records, clicks and votes don't identify you and are kept to see trends.</li>
</ul>

<h2>Your choices and rights</h2>
<ul>
<li>Delete a saved plan from your plans any time.</li>
<li>Ask us to see, correct or delete your information, or to close your account: {contact}. We'll answer within 30 days.</li>
<li>Disconnect ChatGPT or Claude by removing Basesheet in the assistant's settings.</li>
<li>Clear your browser's site data to reset the plan count.</li>
<li>Depending on where you live (for example California or the EU), you may have more rights under local law. We honor these requests
for everyone, wherever you live.</li>
</ul>

<h2>Children</h2>
<p>Basesheet is a professional tool and isn't directed to children under 13. We don't knowingly collect their information; if you
think we have, tell us and we'll delete it.</p>

<h2>Security</h2>
<p>Data is sent over HTTPS, account records are stored with access controls, and sign-in uses one-time emailed links. No system is
perfectly secure, but we take reasonable steps to protect your information.</p>

<h2>Changes</h2>
<p>If we change this policy, we'll update the date at the top. Significant changes will be noted on the site.</p>

<h2>Professional use</h2>
<p>Outputs are planning-level. Verify conditions in the field and with a licensed surveyor before relying on them.</p>
"""
    return layout("Privacy · Basesheet", "/privacy", body,
                  description="What Basesheet collects, why, who it's shared with, how long it's kept, and your choices.")


def settings() -> str:
    """/plans/settings: account, Pro and billing, office standards. Guests get the sign-in form."""
    body = """<div class="app"><section class="appsec">
<h1 id="sh">Settings</h1>
<p class="lede" id="plede"></p>
<div id="pmsg" class="note" aria-live="polite"></div>
<div id="probar" class="probar" hidden></div>
<form id="signin" class="savef" hidden><input type="email" name="email" required maxlength="254" placeholder="Your email" aria-label="Email">
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><button>Email me a sign-in link</button>
<label class="check fine news"><input type="checkbox" name="news" checked> Email me occasional product news</label></form>
<section id="office" hidden>
<h2>Your office</h2>
<p class="note">Used on every base plan you build while signed in: your title block on each PDF sheet, and your CAD layer names.</p>
<form id="firmf" class="firmf">
<label>Firm name <input name="name" maxlength="80"></label>
<label>Address, phone, website (up to 4 lines) <textarea name="lines" rows="3" maxlength="400"></textarea></label>
<label>Prepared by <input name="prepared_by" maxlength="80" placeholder="Name or initials"></label>
<label>Logo (PNG or JPG, under 600 KB) <input type="file" name="logo" accept="image/png,image/jpeg"><img id="logoprev" alt="" hidden></label>
<label class="check" id="rmlogo-row" hidden><input type="checkbox" name="remove_logo"> Remove logo</label>
<label>CAD layer names <select name="layer_preset"><option value="default">Default (SITE-*)</option><option value="ncs">NCS-style (V-PROP-LINE…)</option><option value="custom">Custom…</option></select></label>
<label id="lmrow" hidden>Your layer names, one per line: <code>SITE-PARCEL = L-PROP-LINE</code> <textarea name="layer_map" rows="6" style="font-family:ui-monospace,monospace"></textarea></label>
<div><button>Save office settings</button> <span id="firmmsg" class="note" aria-live="polite"></span></div>
</form>
</section>
<p class="fine" id="signout-row" hidden><span id="who"></span> · <button type="button" class="linkbtn" id="signout" style="padding:0">Sign out</button></p>
<p class="fine" id="news-row" hidden><label class="check"><input type="checkbox" id="newscb"> Email me occasional product news (a few times a year; unsubscribe any time)</label></p>
</section></div>"""
    script = """<script>
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const msg=document.getElementById('pmsg'),signin=document.getElementById('signin');
const q=new URLSearchParams(location.search);
if(q.get('link')==='expired')msg.innerHTML='<span class="err">That sign-in link has expired. Enter your email for a new one.</span>';
if(q.get('link')==='bad')msg.innerHTML='<span class="err">That sign-in link didn\\'t work. Enter your email for a new one.</span>';
async function load(){
 const me=await (await fetch('/api/me')).json().catch(()=>({}));
 if(!me.email){document.getElementById('sh').textContent='Sign in';document.title='Sign in · Basesheet';document.getElementById('plede').textContent=me.can_sign_up?'Sign in to keep every plan you build. No password: we email you a link and a code.':'Accounts aren\\'t available yet.';signin.hidden=!me.can_sign_up;return}
 document.getElementById('signout-row').hidden=false;document.getElementById('who').textContent='Signed in as '+me.email;
 fetch('/api/news').then(r=>r.json()).then(n=>{const cb=document.getElementById('newscb');cb.checked=!!n.on;document.getElementById('news-row').hidden=false;
  cb.onchange=()=>fetch('/api/news',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({on:cb.checked})})}).catch(()=>{});
}
signin.onsubmit=async e=>{e.preventDefault();
 const r=await fetch('/api/auth/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:signin.email.value,website:signin.website.value,news:!!(signin.news&&signin.news.checked)})});
 const k=await r.json().catch(()=>({}));
 if(r.ok){signin.hidden=true;msg.innerHTML='<span class="ok">Check your email for the sign-in link. It works for 30 minutes.</span>'+(k.dev_link?' <a href="'+esc(k.dev_link)+'">Dev: open link</a> (code '+esc(k.dev_code)+')':'');window.bsCode&&bsCode(msg,signin.email.value,{back:'/plans/settings'})}
 else{msg.innerHTML='<span class="err">'+esc(k.error||'Something went wrong.')+'</span>'}};
document.getElementById('signout').onclick=async()=>{await fetch('/api/auth/logout',{method:'POST'});location.href='/plans/settings'};
load();
const bar=document.getElementById('probar');
async function proBar(tries){
 const s=await (await fetch('/api/billing/status')).json().catch(()=>({}));
 if(!s.signed_in||(!s.live&&!s.pro&&!s.has_billing))return;
 const when=s.period_end?new Date(s.period_end*1000).toLocaleDateString():'';
 if(s.pro){bar.innerHTML='<b>Basesheet Pro</b><span class="note">'+(s.cancel_at_period_end?'ends ':'renews ')+esc(when)+'</span>'+
   '<a href="/plans/batch">Batch runs</a><a href="#office">Office settings</a><button type="button" class="linkbtn" id="billing">Manage billing</button>';bar.hidden=false;office();
  document.getElementById('billing').onclick=async()=>{const r=await fetch('/api/billing/portal',{method:'POST'});const k=await r.json().catch(()=>({}));if(k.url)location.href=k.url;else msg.innerHTML='<span class="err">'+esc(k.error||'Billing isn\\'t reachable right now.')+'</span>'};
  document.getElementById('plede').textContent='Pro keeps up to 500 plans. Your office settings go on every plan you build.';
  if(q.get('pro')==='1')msg.innerHTML='<span class="ok">Welcome to Pro. Test fits, batch runs and office settings are on.</span>';return}
 if(q.get('pro')==='1'&&tries<6){bar.innerHTML='<span class="note">Payment received. Turning on Pro…</span>';bar.hidden=false;setTimeout(()=>proBar(tries+1),2000);return}
 if(s.live){bar.innerHTML='<b>Get Pro'+(s.price?' · '+esc(s.price.label):'')+(s.prices&&s.prices.year?' or '+esc(s.prices.year.label):'')+'</b><span class="note">Unlimited plans, batch runs, office standards, experimental test fits, 500 saved plans.</span>'+
   '<a href="/pricing">Details</a><label class="check fine"><input type="checkbox" id="agree"> I agree to the <a href="/terms" target="_blank">Terms</a> and will have everything checked by a licensed surveyor and the jurisdiction</label><button type="button" id="getpro">Get Pro</button>';bar.hidden=false;
  document.getElementById('getpro').onclick=async()=>{if(!document.getElementById('agree').checked){msg.innerHTML='<span class="err">Please tick the box to accept the Terms first.</span>';return}
   const r=await fetch('/api/billing/checkout',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({accept_terms:s.terms_version})});const k=await r.json().catch(()=>({}));if(k.url)location.href=k.url;else msg.innerHTML='<span class="err">'+esc(k.error||'Checkout isn\\'t working right now.')+'</span>'}}}
async function office(){const sec=document.getElementById('office'),ff=document.getElementById('firmf'),fm=document.getElementById('firmmsg');
 const r=await fetch('/api/firm');if(!r.ok)return;const p=await r.json();sec.hidden=false;
 ff.name.value=p.name||'';ff.lines.value=(p.lines||[]).join('\\n');ff.prepared_by.value=p.prepared_by||'';ff.layer_preset.value=p.layer_preset||'default';ff.layer_map.value=p.layer_map||'';
 const prev=document.getElementById('logoprev'),syncLm=()=>{document.getElementById('lmrow').hidden=ff.layer_preset.value!=='custom'};syncLm();ff.layer_preset.onchange=syncLm;
 if(p.has_logo){prev.src='/api/firm/logo?'+Date.now();prev.hidden=false;document.getElementById('rmlogo-row').hidden=false}
 let logo=null;ff.logo.onchange=()=>{const f=ff.logo.files[0];if(!f)return;if(f.size>600000){fm.innerHTML='<span class="err">That logo is over 600 KB.</span>';ff.logo.value='';return}
  const rd=new FileReader();rd.onload=()=>{logo=rd.result;prev.src=logo;prev.hidden=false};rd.readAsDataURL(f)};
 ff.onsubmit=async e=>{e.preventDefault();fm.textContent='Saving…';
  const body={name:ff.name.value,lines:ff.lines.value,prepared_by:ff.prepared_by.value,layer_preset:ff.layer_preset.value,layer_map:ff.layer_map.value,remove_logo:ff.remove_logo.checked,...(logo?{logo}:{})};
  const r=await fetch('/api/firm',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});const k=await r.json().catch(()=>({}));
  fm.innerHTML=r.ok?'<span class="ok">Saved. Your next base plan will use it.</span>':'<span class="err">'+esc(k.error||'Couldn\\'t save.')+'</span>';
  if(r.ok){logo=null;if(!k.has_logo){prev.hidden=true;document.getElementById('rmlogo-row').hidden=true}else document.getElementById('rmlogo-row').hidden=false;ff.remove_logo.checked=false}}}
proBar(0);
</script>"""
    return layout("Settings · Basesheet", "/plans/settings", body, script, app="settings", description="Your Basesheet account, Pro and office settings.")


FIRMS_PAGE = os.environ.get("FIRMS_PAGE", "") not in ("", "0", "false")  # hosted site only


def pricing(prices: dict | None, anon: int, free: int) -> str:
    """Plans and pricing for people sent from ChatGPT or Claude: information only, no checkout (the assistant stores
    don't allow linking an app to a purchase)."""
    m, y = (prices or {}).get("month"), (prices or {}).get("year")
    price = " or ".join(escape(p["label"]) for p in (m, y) if p) or "monthly or yearly"
    allowance = (f"{anon} plans a month without an account, {free} with a free account (no password)." if anon and free
                 else f"{free} plans a month with a free account." if free else "Free for everyday use.")
    body = f"""
<h1>Plans and pricing</h1>
<h2>Free</h2>
<ul>
<li>{allowance}</li>
<li>Every export: DXF for CAD, SketchUp terrain, Civil 3D LandXML, GIS layers, KML and the PDF summary.</li>
<li>Works the same in ChatGPT and Claude once you connect your Basesheet account.</li>
</ul>
<h2>Basesheet Pro · {price}</h2>
{PRO_FEATURES}<p>To subscribe, visit basesheet.site. Cancel any time.</p>
<h2>Open source</h2>
<p>The core tool is MIT-licensed, so you can <a href="{REPO_URL}">run your own copy</a> with no limits.</p>
"""
    return layout("Plans and pricing · Basesheet", "/pricing", body,
                  description="Basesheet plans: free monthly plans, and Basesheet Pro for unlimited plans, batch runs and your office title block.")


def pro_live() -> bool:
    try:
        from .billing import live
    except ImportError:
        return False
    return live()


PRO_FEATURES = """<ul>
<li><b>Unlimited plans:</b> no monthly limit.</li>
<li><b>Your office standards:</b> your firm name, address and logo in a title block on every PDF sheet, and your CAD layer names on every run.</li>
<li><b>Batch runs:</b> up to 50 sites at once, with a summary table (parcel size, flood zone, slope, wetlands, soils, zoning) and every plan in one download.</li>
<li><b>500 saved plans</b> instead of 25.</li>
<li><b>Experimental test fits:</b> buildable area after setbacks and buffers, maximum units, parking, and a rough building and
parking layout you can open in CAD, where draft zoning rule sheets exist. A starting point to check, never a zoning determination.</li>
</ul>
"""


PROMO = {"code": "YEAREND", "text": "Through December 31: Pro is $199 for the year with code YEAREND on the yearly plan.", "until": "2026-12-31"}


def _promo_line() -> str:
    """A limited-time offer above the plans, shown through its last day (Pacific time)."""
    from datetime import datetime, timedelta, timezone

    today = (datetime.now(timezone.utc) - timedelta(hours=8)).date().isoformat()
    return f'<p class="promo"><b>{escape(PROMO["text"])}</b></p>' if _promo_on() else ""


def _promo_on() -> bool:
    from datetime import datetime, timedelta, timezone

    return bool(PROMO) and (datetime.now(timezone.utc) - timedelta(hours=8)).date().isoformat() <= PROMO["until"]


def pro(prices: dict | None) -> str:
    m, y = (prices or {}).get("month"), (prices or {}).get("year")
    if m and y:  # choose monthly or yearly
        save = f" (save {y['saving_pct']}%)" if y.get("saving_pct") else ""
        yr = _promo_on()  # the year-end code only works on the yearly plan, so start there while it runs
        choice = (f'<div class="ivs"><label class="check"><input type="radio" name="iv" value="month"{"" if yr else " checked"}> {escape(m["label"])}</label>'
                  f'<label class="check"><input type="radio" name="iv" value="year"{" checked" if yr else ""}> {escape(y["label"])}{escape(save)}</label></div>')
    else:
        choice = f'<p class="price">{escape(m["label"]) if m else "Monthly"}</p>'

    anon, acct = _allowances()
    free = (f"{anon} plans a month, {acct} with a free account" if anon and acct else "Free for everyday use")
    body = f"""
<h1>Plans and pricing</h1>
<p class="lede">Basesheet is free for everyday use. Pro is for offices that run regular site studies: no monthly limit, plus
the features that take real work to build and keep accurate. It also pays for the zoning research behind them.</p>
{_promo_line()}<div class="pricegrid">
<div class="freecard"><div class="mono tag">Free</div><p class="price">$0</p><ul><li>{escape(free)}</li><li>Every file format</li>
<li>Zoning lookup where covered</li><li>25 saved plans with a free account</li></ul><p><a class="btns" href="/plans">Build a plan</a></p></div>
<div class="procard"><div class="mono tag">Pro</div>
{choice}<p class="note">Cancel any time.</p>
{PRO_FEATURES}<div id="probox"><div id="emailrow" class="proemail" hidden><label for="proemail">Email address</label>
<input id="proemail" type="email" maxlength="254" autocomplete="email" required>
<p class="fine" id="emailnote">Your Pro subscription will be associated with this email.</p></div>
<label class="check"><input type="checkbox" id="agree"> I've read the <a href="/terms" target="_blank">Terms</a>. I understand that test fits and everything else Basesheet makes are unverified, planning-level information, and I'll have them checked by a licensed surveyor and the jurisdiction before relying on them.</label>
<p><button type="button" id="subscribe">Get Pro</button></p></div>
<p id="promsg" class="note" aria-live="polite"></p>
</div></div>
<h2>Fine print</h2>
<ul>
<li>Test fits are planning-level, from rule sheets that cite the zoning code. Each one says whether it's been checked by a professional. Confirm with the jurisdiction before relying on it.</li>
<li>Payments are handled by Stripe; Basesheet never sees your card. Pro renews each month or year, depending on the plan you choose; cancel any time from Settings and it ends at the end of the period you've paid for. See the <a href="/terms">Terms</a>.</li>
<li>Prefer to run it yourself? The core tool is open source (MIT) and <a href="{REPO_URL}">always available on GitHub</a>, with no limits. The hosted zoning lookup and Pro features aren't part of it.</li>
<li>Questions or a firm with several people? {CONTACT_HTML}</li>
</ul>
"""
    script = """<script>
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const box=document.getElementById('probox'),msg=document.getElementById('promsg');
if(new URLSearchParams(location.search).has('cancelled'))msg.textContent='Checkout cancelled. Nothing was charged.';
fetch('/api/billing/status').then(r=>r.json()).then(s=>{
 if(s.pro){box.innerHTML='<p class="ok">You have Pro.</p> <a href="/plans/settings">Billing and office settings</a>';return}
 const row=document.getElementById('emailrow');row.hidden=false;
 if(s.signed_in){row.innerHTML='<p class="fine">Your Pro subscription will be associated with <b>'+esc(s.email||'your account')+'</b>. Not you? <button type="button" class="linkbtn" id="proout" style="padding:0">Sign out</button></p>';
  document.getElementById('proout').onclick=async()=>{await fetch('/api/auth/logout',{method:'POST'});location.reload()}}
 else{const em=document.getElementById('proemail');em.oninput=()=>{fix=null;document.getElementById('emailnote').textContent='Your Pro subscription will be associated with this email.'}}
 GUEST=!s.signed_in;TV=s.terms_version;document.getElementById('subscribe').onclick=startCheckout});
let TV='',GUEST=false,fix=null;
const TYPO={'gmial.com':'gmail.com','gmai.com':'gmail.com','gamil.com':'gmail.com','gmail.co':'gmail.com','gmail.con':'gmail.com','gnail.com':'gmail.com',
 'hotmial.com':'hotmail.com','hotnail.com':'hotmail.com','hotmail.co':'hotmail.com','yahoo.co':'yahoo.com','yaho.com':'yahoo.com','outlok.com':'outlook.com',
 'outlook.co':'outlook.com','iclod.com':'icloud.com','icloud.co':'icloud.com'};
async function startCheckout(){let email='';
 if(GUEST){const em=document.getElementById('proemail');email=em.value.trim();
  if(!em.checkValidity()||!email){msg.innerHTML='<span class="err">Please enter your email address.</span>';em.focus();return}
  const dom=email.split('@')[1].toLowerCase();
  if(TYPO[dom]&&fix!==email){fix=email;const sug=email.split('@')[0]+'@'+TYPO[dom];
   document.getElementById('emailnote').innerHTML='Did you mean <button type="button" class="linkbtn" id="sug" style="padding:0">'+esc(sug)+'</button>? Click Get Pro again to keep what you typed.';
   document.getElementById('sug').onclick=()=>{em.value=sug;em.oninput()};return}}
 if(!document.getElementById('agree').checked){msg.innerHTML='<span class="err">Please tick the box to accept the Terms first.</span>';return}
 msg.textContent='Opening checkout…';
 const iv=(document.querySelector('input[name=iv]:checked')||{}).value||'month';
 const r=await fetch('/api/billing/checkout',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({accept_terms:TV,interval:iv,email:email})});const k=await r.json().catch(()=>({}));
 if(k.url)location.href=k.url;else msg.innerHTML='<span class="err">'+esc(k.error||'Checkout isn\\'t working right now.')+'</span>'}
</script>"""
    return layout("Plans and pricing · Basesheet", "/pricing", body, script,
                  description="Basesheet is free for everyday use. Pro adds unlimited plans, your office title block and CAD standards, batch runs and zoning test fits.")


def firms() -> str:
    body = f"""
<h1>For firms</h1>
<p class="lede">Basesheet is free for everyday use and <a href="{REPO_URL}">open source</a>. A few offices that run regular
site studies have asked for firm-specific features, so I'm working with them to improve the tool for professional usage.</p>

<form id="ff" class="ffshort">
<label>Email<input name="email" type="email" required maxlength="254" placeholder="you@office.com"></label>
<label>What would you use it for? (optional)<input name="use" maxlength="300" placeholder="e.g. quick test fits for multifamily sites in Columbus"></label>
<fieldset class="checks"><legend>Interested in (optional)</legend>
<label><input type="checkbox" name="want" value="zoning"> Test fits for my jurisdictions</label>
<label><input type="checkbox" name="want" value="standards"> Our title block and CAD layers</label>
<label><input type="checkbox" name="want" value="batch"> Batch runs</label>
<label><input type="checkbox" name="want" value="coverage"> Parcel lines where I work</label>
</fieldset>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<div><button>Get early access</button> <span class="fine" id="ffmsg"></span></div>
<p class="fine">I'll only use this to reply to you. See <a href="/privacy">Privacy</a>.</p>
</form>

<h2>Free for everyday use</h2>
<ul>
<li>Site context from any US address: parcel, neighbors, roads, contours, slope, soils, flood, wetlands, aerial.</li>
<li>Every export: DXF, SketchUp terrain, LandXML, GIS, KML and the PDF summary.</li>
{allowance_li()}<li>Multi-parcel sites, your own CAD layer names, and the zoning lookup where it's available.</li>
<li>Open source: the core tool is MIT-licensed, so you can always <a href="{REPO_URL}">run your own copy</a> with no limits.</li>
</ul>

<h2>What I'm working on with firms</h2>
<ul>
<li><b>Experimental test fits:</b> buildable area after setbacks and buffers, maximum units, parking, and a building and parking layout you can open in CAD, where zoning rule sheets exist. Always a starting point to check, never a zoning determination.</li>
<li><b>Your office standards on every output:</b> your title block and logo on the PDF, your CAD layer standard set up once for the whole office.</li>
<li><b>Batch runs:</b> many sites at once, for feasibility studies and site selection.</li>
<li><b>Parcel lines where you work,</b> including counties the free tool doesn't cover yet.</li>
</ul>

"""
    script = """<script>
document.getElementById('ff').onsubmit=async e=>{e.preventDefault();const f=e.target,m=document.getElementById('ffmsg');
 const d=Object.fromEntries(new FormData(f));d.want=[...f.querySelectorAll('input[name=want]:checked')].map(x=>x.value);
 const r=await fetch('/api/firms',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d)});
 const j=await r.json().catch(()=>({}));
 if(r.ok){f.innerHTML='<p class="ok"><b>Thanks, got it.</b> I\\'ll be in touch by email.</p>'}else{m.textContent=j.error||'Something went wrong.';m.className='fine err'}};
</script>"""
    return layout("For firms · Basesheet", "/firms", body, script,
                  description="Basesheet is free for everyday use. For offices that run regular site studies: unlimited plans, batch runs, your title block and CAD standards, and experimental test fits, built with early firms.")
