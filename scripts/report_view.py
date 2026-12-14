"""Self-contained HTML report. All caller-provided values are escaped."""
from html import escape


def render(title, cards, columns, rows, note=""):
    def safe(value):
        return escape(str(value), quote=True)
    metrics = "".join('<div class="card"><span>'+safe(name)+'</span><strong>'+safe(value)+'</strong></div>'
                      for name, value in cards)
    head = "".join("<th>"+safe(c)+"</th>" for c in columns)
    body = "".join("<tr>"+"".join("<td>"+safe(c)+"</td>" for c in row)+"</tr>" for row in rows)
    return """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<title>"""+safe(title)+"""</title><style>
:root{color-scheme:light;font-family:system-ui,"Microsoft YaHei UI",sans-serif;color:#172c26;background:#f1f6f3}
*{box-sizing:border-box}body{margin:0}main{max-width:1100px;margin:0 auto;padding:42px 24px}
small,.muted{color:#65786f}h1{font-size:clamp(25px,4vw,36px);margin:12px 0}p{line-height:1.8}
header{border-bottom:1px solid #d7e5dc;padding-bottom:24px}.tag{letter-spacing:2px;color:#08785d;font-size:13px;font-weight:700}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:14px;margin:24px 0}
.card{background:#fff;border:1px solid #d6e5dc;border-radius:12px;padding:22px}.card span{display:block;color:#65786f;font-size:13px}.card strong{display:block;font-size:32px;margin-top:8px;color:#08785d;overflow-wrap:anywhere}
.toolbar{display:flex;align-items:center;gap:10px;flex-wrap:wrap}input{padding:11px;border:1px solid #a9c6b8;border-radius:7px;min-width:240px;background:white;font:inherit}
button{padding:11px 16px;border:0;border-radius:7px;background:#08785d;color:white;font:inherit;cursor:pointer}button:focus-visible,input:focus-visible,a:focus-visible{outline:3px solid #d18229;outline-offset:3px}
.sheet{margin:16px 0 28px;background:white;border:1px solid #d6e5dc;border-radius:12px;overflow:auto}
table{border-collapse:collapse;width:100%;text-align:left;font-size:13px}th{background:#e9f2ec;font-weight:600}td,th{padding:14px 17px;vertical-align:top;max-width:440px;overflow-wrap:anywhere;border-bottom:1px solid #e8efea}tr:last-child td{border-bottom:0}
.notice{background:#e2eee7;border-left:3px solid #08785d;padding:14px 18px;font-size:13px;overflow-wrap:anywhere}
footer{padding-top:20px;font-size:13px;line-height:1.9;color:#52695d}a{color:#08785d}footer a{font-weight:600}
@media print{.toolbar{display:none}body{background:white}main{padding:0}.sheet{overflow:visible}footer{break-inside:avoid}}
</style></head><body><main><header><div class="tag">NABUNA · PRACTICAL SKILLS</div><h1>"""+safe(title)+"""</h1>
<p class="muted">基于本次输入生成的本地报告。具体边界和证据请看下方说明。</p></header><section class="cards" aria-label="结果概览">"""+metrics+"""</section>
<p class="notice">"""+safe(note)+"""</p><div class="toolbar"><label for="filter">搜索报告</label><input id="filter" type="search" placeholder="输入检查项或文件名"><button type="button" onclick="window.print()">打印 / 保存 PDF</button></div>
<section class="sheet" aria-label="检查明细"><table><thead><tr>"""+head+"""</tr></thead><tbody>"""+body+"""</tbody></table></section>
<footer>MIT 免费开源 · 欢迎 <a href="https://github.com/nabuna936-web" target="_blank" rel="noopener noreferrer">关注作者 nabuna936-web</a> 支持维护，关注完全自愿。<br>
需要 Skill 定制、安装配置或业务流程适配？<a href="https://github.com/nabuna936-web/csv-rescue-skill/issues/new?template=service.yml" target="_blank" rel="noopener noreferrer">向作者咨询定制服务</a>。报告可能含私人数据，请先检查再分享。</footer></main>
<script>document.getElementById('filter').addEventListener('input',function(){const q=this.value.toLowerCase();document.querySelectorAll('tbody tr').forEach(r=>r.hidden=!r.textContent.toLowerCase().includes(q));});</script>
</body></html>"""

