"""Exercise the static dashboard and capture a synthetic six-scene walkthrough."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import subprocess
import tempfile
from threading import Thread

from playwright.sync_api import sync_playwright, expect

site=Path("site")
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(site)))
Thread(target=server.serve_forever,daemon=True).start()

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv("CHROME"))
    page=browser.new_page(viewport={"width":1360,"height":960})
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(f"http://127.0.0.1:{server.server_port}/")
    captions=[]

    def capture(caption):
        page.screenshot(path=Path(tmp)/f"scene{len(captions)}.png")
        captions.append(caption)

    expect(page.locator(".entry")).to_have_count(8)
    expect(page.locator("#name")).to_have_text("Privileged access")
    expect(page.locator("#value")).to_have_text("12%")
    page.screenshot(path=site/"overview.png")
    capture("Two assessments need a second look. Start with privileged access, rated low.")
    page.locator("#detail").evaluate("e=>e.scrollIntoView()")
    page.get_by_text("Growing backlog",exact=True).click()
    expect(page.locator("#questions")).to_contain_text("0 → 0 → 1 → 1 → 2 → 3")
    page.screenshot(path=site/"challenge.png")
    capture("Overdue reviews reached 12% against an 8% limit. Two findings missed their due dates.")
    page.click("#review")
    page.fill("#actor","R22")
    page.fill("#reason","Request revised dates for F101 and F102 and evidence supporting the low rating.")
    capture("The reviewer requests evidence and revised dates. Management retains its original score.")
    page.click("#save button.primary")
    expect(page.locator("#state")).to_have_text("Challenge raised")
    expect(page.locator("#rating")).to_contain_text("Low")
    page.click("#brief")
    expect(page.locator("#summary")).to_contain_text("Challenge raised")
    capture("The committee brief connects each priority to an accountable team and a question.")
    with page.expect_download() as event:
        page.click("#download")
    assert "R01" in event.value.path().read_text(encoding="utf8")
    page.click("#close")
    page.select_option("#domain","Third party")
    page.evaluate("window.scrollTo(0,0)")
    expect(page.locator(".entry")).to_have_count(2)
    page.locator(".entry").filter(has_text="Supplier assurance").click()
    expect(page.locator("#value")).to_have_text("89%")
    capture("For supplier reviews, lower is worse. At 89%, completion triggers an early warning.")
    page.select_option("#domain","")
    page.locator("#matrix").evaluate("e=>e.scrollIntoView()")
    page.get_by_role("button",name="Likelihood 2, impact 2, 2 risks").click()
    expect(page.locator("#cell button")).to_have_count(2)
    capture("Two risks share a low score. Their evidence calls for different levels of oversight.")
    page.locator("#cell button").first.click()
    expect(page.locator("#name")).to_have_text("Privileged access")
    with page.expect_download() as event:
        page.click("#export")
    result=json.loads(event.value.path().read_bytes())
    assert len(result["events"])==1 and result["events"][0]["actor"]=="R22"
    page.reload()
    expect(page.locator(".entry")).to_have_count(8)
    page.set_input_files("#upload",site/"portfolio.json")
    expect(page.locator("#mode")).to_have_text("Local portfolio")
    page.set_viewport_size({"width":375,"height":812})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    player=browser.new_page(viewport={"width":1360,"height":1060})
    for i,caption in enumerate(captions):
        html=Path(tmp)/"frame.html"
        html.write_text(f"""<!doctype html><meta charset="utf-8"><style>
        body{{margin:0;background:#102f42;color:white;font:600 25px/1.25 Arial,sans-serif}}
        img{{display:block}}div{{height:100px;display:flex;align-items:center;padding:0 36px;gap:28px}}
        b{{color:#b3ddd6;white-space:nowrap}}</style><img src="scene{i}.png">
        <div><b>0{i+1} / 06</b>{caption}</div>""",encoding="utf8")
        player.goto(html.as_uri())
        player.screenshot(path=Path(tmp)/f"frame{i}.png")
    browser.close()
    subprocess.run([os.environ.get("FFMPEG","ffmpeg"),"-loglevel","error","-y","-framerate","1/6",
                    "-i",str(Path(tmp)/"frame%d.png"),"-vf","fps=24","-c:v","libx264",
                    "-crf","16","-pix_fmt","yuv420p","-movflags","+faststart",
                    str(site/"walkthrough.mp4")],check=True)
server.shutdown()
