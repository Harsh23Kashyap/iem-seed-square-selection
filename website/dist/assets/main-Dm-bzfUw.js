(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const i of document.querySelectorAll('link[rel="modulepreload"]'))o(i);new MutationObserver(i=>{for(const r of i)if(r.type==="childList")for(const n of r.addedNodes)n.tagName==="LINK"&&n.rel==="modulepreload"&&o(n)}).observe(document,{childList:!0,subtree:!0});function a(i){const r={};return i.integrity&&(r.integrity=i.integrity),i.referrerPolicy&&(r.referrerPolicy=i.referrerPolicy),i.crossOrigin==="use-credentials"?r.credentials="include":i.crossOrigin==="anonymous"?r.credentials="omit":r.credentials="same-origin",r}function o(i){if(i.ep)return;i.ep=!0;const r=a(i);fetch(i.href,r)}})();async function _(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const t=await e.json();if(t.schema!==1||!Array.isArray(t.claims))throw new Error("unexpected data shape");return t}function U(e,t){try{const a=localStorage.getItem(e);if(!a)return t;const o=JSON.parse(a);return typeof o=="object"&&o!==null?{...t,...o}:t}catch{return t}}function T(e,t){try{localStorage.setItem(e,JSON.stringify(t))}catch{}}function j(e,t,a,o){const i={schema:1,package_version:a.package_version,data_sha256:a.data_sha256,claim_ids:o,exported_at:new Date().toISOString(),...t},r=new Blob([JSON.stringify(i,null,1)],{type:"application/json"}),n=document.createElement("a");n.href=URL.createObjectURL(r),n.download=e,n.click(),URL.revokeObjectURL(n.href)}const E=window.matchMedia("(prefers-reduced-motion: reduce)");class A{constructor(t,a,o,i){this.steps=t,this.intervalMs=a,this.onStep=o,this.onState=i,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(E.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}const M=["44","78","92"],S="iem-seed-squares-prefs",f=document.querySelector("#status"),I=document.querySelector("#error"),c=document.querySelector("#app"),$=e=>e.replace(/[&<>"]/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[t]),p=e=>(e*100).toFixed(2);function w(e,t){const a=e.claims.find(o=>o.id===t);if(!a)throw new Error(`claim ${t} missing`);return a}function u(e,t){const a=w(e,t);return`<p class="claim">${$(a.text)} <span class="tag">${$(a.id)}, ${$(a.label)}</span></p>`}function C(e,t){const o=M.map(r=>{const n=Number(r),h=(128-n)/2,l=[r===e.pick?"sq-pick":"",r==="78"?"sq-fixed":"","sq"].join(" ").trim(),d=r===e.best?`<rect class="sq-best" x="${h}" y="${h-3}" width="9" height="3"></rect>`:"";return`<rect class="${l}" x="${h}" y="${h}" width="${n}" height="${n}"></rect>${d}<text class="sq-label" x="${h+n-9}" y="${h+6}">${r}</text>`}).join(""),i=Array.from({length:7},(r,n)=>(n+1)*16).map(r=>`<line x1="${r}" y1="0" x2="${r}" y2="128"></line><line x1="0" y1="${r}" x2="128" y2="${r}"></line>`).join("");return`<svg class="plate" viewBox="-2 -6 132 136" role="img" aria-labelledby="${t}"><title id="${t}">Image ${e.id}: the three starting squares drawn to scale. The error rule picked the ${e.pick} square, the IoU-best was the ${e.best} square.</title><g class="grid">${i}</g><rect class="frame" x="0" y="0" width="128" height="128"></rect>${o}</svg>`}function P(e){const t=M.map(a=>{const o=e.squares[a],i=[a===e.pick?"rule's pick":"",a==="78"?"fixed arm":"",a===e.best?"IoU-best":""].filter(Boolean).join(", ");return`<tr><th scope="row">${a}</th><td>${o.err.toFixed(3)}</td><td>${p(o.iou)}</td><td>${p(o.dice)}</td><td>${p(o.acc)}</td><td>${i||"none"}</td></tr>`}).join("");return`<div class="scroll-region" role="region" aria-label="Saved values for image ${e.id}" tabindex="0"><table><caption>Saved values for image ${e.id}, one run per starting square</caption><thead><tr><th scope="col">Square side</th><th scope="col">Inpainting error</th><th scope="col">IoU</th><th scope="col">DICE</th><th scope="col">Accuracy</th><th scope="col">Marks</th></tr></thead><tbody>${t}</tbody></table></div>`}function O(e){const t=e.squares[e.pick].iou,a=e.squares[78].iou,o=(t-a)*100;if(e.pick==="78"||Math.abs(o)<1e-9)return`Image ${e.id}: the rule picked the ${e.pick} square and both arms score IoU ${p(a)}, so this image is not a discordant pair.`;const i=o>0?"selection is better":"the fixed 78 square is better";return`Image ${e.id}: selection picked the ${e.pick} square (IoU ${p(t)}); the fixed 78 square scored ${p(a)}. Difference ${o>0?"+":"minus "}${Math.abs(o).toFixed(2)} points: ${i}.`}function F(e){const t=w(e,"C3").display_values,a=w(e,"C4").display_values,o=[[`Square ${a[0]} alone`,a[1]],[`Square ${a[4]} alone`,a[5]],["Random pick of three",t[3]],["Selection by error",t[2]],[`Fixed ${t[0]} square`,t[1]],["Oracle best of three (uses labels)",t[4]]],i=60,r=80,n=100,h=d=>(d-i)/(r-i)*n;return`<figure class="chart"><figcaption>Mean IoU over the same 360 test images, by arm. Track spans IoU 60 to 80.</figcaption><ol class="dots">${o.map(([d,g],b)=>{const y=d.startsWith("Selection")?"dot-pick":d.startsWith("Fixed")?"dot-fixed":"dot";return`<li><span class="arm">${$(d)}</span><span class="track" aria-hidden="true"><span class="${y}" style="left:${h(Number(g)).toFixed(2)}%"></span></span><span class="val">${g}</span></li>`.replace("<li>",`<li data-i="${b}">`)}).join("")}</ol></figure>`}function N(e){const t=e.cases,a=new Map(t.map(s=>[s.id,s])),o=U(S,{filter:"all",caseId:t[0].id});let i=["all","fixed","selection","matched"].includes(o.filter)?o.filter:"all",r=a.get(Number(o.caseId))??t[0];const n=t.find(s=>s.pick!=="78"&&s.squares[s.pick].iou!==s.squares[78].iou)??t[0],h={all:()=>!0,fixed:s=>s.squares[s.pick].iou<s.squares[78].iou,selection:s=>s.squares[s.pick].iou>s.squares[78].iou,matched:s=>s.pick===s.best},l=w(e,"C1").display_values;c.innerHTML=`
  <section class="split" aria-labelledby="q">
    <div class="lead">
      <h1 id="q">Does the starting square matter when IEM cuts a flower from its background?</h1>
      <p>IEM, from CVPR 2021, segments an object with no labels. It looks for the mask whose inside is hardest to fill in (inpaint) from the outside, and the outside hardest to fill in from the inside. Each run starts from a centred square. The paper tries three squares and keeps the run with the highest inpainting error; the released code uses one square, side 78.</p>
      <h2 class="h-small">Flowers: the paper on ${l[1]} test images, our check on 100 validation images</h2>
      ${u(e,"C7")}
      <p><a class="action" href="#inspect">Inspect a saved image</a></p>
    </div>
    <figure class="lead-plate">
      ${C(n,"lead-plate-title")}
      <figcaption>A saved example, image ${n.id}: the three starting squares at true scale on the 128 frame. Solid outline: the square the error rule picked. Dashed: the fixed 78. Small tab: the IoU-best square. Inpainting error ${n.squares[n.pick].err.toFixed(3)} for the pick; IoU ${p(n.squares[n.pick].iou)} against ${p(n.squares[78].iou)} for the fixed square.</figcaption>
    </figure>
  </section>

  <section aria-labelledby="paper">
    <h2 id="paper">The paper: what IEM set out to do</h2>
    <p>The question in the paper: can a model find the object in an image without any masks to learn from? IEM's answer is a criterion. A good foreground is one that the background cannot predict, so the method grows a mask to maximise the inpainting error between the two regions. It needs no training for this first phase; the paper later trains a segmentation network on these masks, which we did not run.</p>
    <ol class="steps">
      <li>Start from a centred square mask.</li>
      <li>Blur-based inpainting fills the foreground from the background and the background from the foreground.</li>
      <li>Move pixels between the two regions in the direction that raises the error, with a smoothness term.</li>
      <li>The paper runs this from three starting squares and keeps the run with the highest final error.</li>
    </ol>
    <h3>How close our reimplementation came: fixed 78 square, 100 validation images</h3>
    <p>Claim C7, on the first screen, gives the three numbers side by side. Accuracy, IoU and DICE all fell inside the tolerances we set before the run. The validation images are a different split from the paper's test images, so this is a fidelity check, not a reproduction of the full table.</p>
  </section>

  <section aria-labelledby="study">
    <h2 id="study">Our study: three squares against the single 78 square, ${l[0]} test images</h2>
    <p>The paper describes the three-square choice; the code it released uses one square. The paper does not report a comparison between the two. We sealed a protocol, then ran both arms on the first ${l[0]} of the ${l[1]} test images. Our setup differs from the paper's: a fresh reimplementation at 128 by 128, on part of the test split, on CPU.</p>
    <h3>Primary result: selection minus the fixed 78 square, ${l[0]} test images</h3>
    ${u(e,"C1")}
    ${u(e,"C2")}
    <h3>Paired images: where the two arms differ, ${l[0]} test images</h3>
    ${u(e,"C5")}
    <h3>Why: which square the rule picked, ${l[0]} test images</h3>
    ${u(e,"C6")}
    <h3>Mean IoU by arm, ${l[0]} test images</h3>
    ${F(e)}
    ${u(e,"C3")}
    ${u(e,"C4")}
  </section>

  <section id="inspect" aria-labelledby="inspect-h" tabindex="-1">
    <h2 id="inspect-h">Inspect one image from the ${l[0]} test images</h2>
    <p>Pick a saved image, see the inpainting error and IoU for each starting square, compare the rule's pick with the fixed square, and export a case card. The values come from the saved per-image record that the validator checked.</p>
    <div class="controls">
      <div class="filters" role="group" aria-label="Show images">
        <button type="button" data-filter="all">All</button>
        <button type="button" data-filter="fixed">Fixed 78 better</button>
        <button type="button" data-filter="selection">Selection better</button>
        <button type="button" data-filter="matched">Rule found the IoU-best</button>
      </div>
      <p id="case-count" aria-live="polite"></p>
      <label for="case">Image id</label>
      <select id="case"></select>
    </div>
    <div class="workbench">
      <div id="case-plate"></div>
      <div>
        <p id="compare" class="compare"></p>
        <div id="case-table"></div>
        <div class="buttons">
          <button id="export" type="button">Export case card (JSON)</button>
          <button id="play" type="button">Walk through the first five shown</button>
          <button id="pause" type="button">Pause</button>
          <span id="playstate" aria-live="polite">paused</span>
        </div>
        <p class="note">The case card carries the data hash and claim ids; <code>website/tools/check_export.py</code> checks it against the saved record.</p>
      </div>
    </div>
  </section>

  <section aria-labelledby="more">
    <h2 id="more">Methods, limits and sources</h2>
    <details><summary>What was checked, and how</summary>
      <h3>Independent validation, ${l[0]} test images</h3>${u(e,"C8")}
      <h3>Clean rerun, first 100 of ${l[0]} test images</h3>${u(e,"C9")}
    </details>
    <details><summary>Limits and what was not run</summary>
      ${u(e,"C10")}
      <p>No masks were saved, so the validator works from per-image records, not pixels. The site shows no flower photographs: the Flowers dataset page states no license.</p>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Paper: Savarese, Kim, Maire, Shakhnarovich, McAllester, "Information-Theoretic Segmentation by Inpainting Error Maximization," CVPR 2021, <a href="https://arxiv.org/abs/2012.07287v3">arXiv 2012.07287v3</a>.</li>
        <li>Released code, read only and not copied (no license file): <a href="https://github.com/lolemacs/iem-code">github.com/lolemacs/iem-code</a>.</li>
        <li>Data: <a href="https://www.robots.ox.ac.uk/~vgg/data/flowers/102/">Oxford 102 Category Flower Dataset</a>, Nilsback and Zisserman; no license stated, so no images are shown here.</li>
        <li>Design review checklist: Unslop by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
    </details>
  </section>`;const d=c.querySelector("#case"),g=c.querySelector("#case-count"),b=c.querySelector("#play"),y=c.querySelector("#pause"),q=c.querySelector("#playstate");let m=[];const v=s=>{r=s,d.value=String(s.id),c.querySelector("#case-plate").innerHTML=C(s,"case-plate-title"),c.querySelector("#case-table").innerHTML=P(s),c.querySelector("#compare").textContent=O(s),T(S,{filter:i,caseId:s.id})},k=()=>{m=t.filter(h[i]),c.querySelectorAll("[data-filter]").forEach(s=>s.setAttribute("aria-pressed",String(s.dataset.filter===i))),d.innerHTML=m.map(s=>`<option value="${s.id}">${s.id}</option>`).join(""),g.textContent=`${m.length} of ${t.length} images shown`,v(m.includes(r)?r:m[0])};c.querySelectorAll("[data-filter]").forEach(s=>s.addEventListener("click",()=>{i=s.dataset.filter,k()})),d.addEventListener("change",()=>{const s=a.get(Number(d.value));s&&v(s)});const x=new A(5,1600,s=>{m[s]&&v(m[s])},s=>{q.textContent=s});E.matches&&(b.hidden=!0,y.hidden=!0,q.textContent="Walk-through off: reduced motion is on. Use the image list."),b.addEventListener("click",()=>x.play()),y.addEventListener("click",()=>x.pause()),c.querySelector("#export").addEventListener("click",()=>{const s=r;j(`iem-seed-case-${s.id}.json`,{kind:"iem seed-square case card",case_id:s.id,source:e.cases_source,source_sha256:e.cases_source_sha256,squares:s.squares,rule_pick:s.pick,iou_best:s.best,fixed_side:"78",selection_minus_fixed_iou:s.squares[s.pick].iou-s.squares[78].iou},e,["C1","C5","C6"])}),k()}async function L(){f.setAttribute("aria-busy","true"),f.textContent="Loading saved results",I.hidden=!0,c.hidden=!0;try{const e=await _();if(!Array.isArray(e.cases)||e.cases.length===0)throw new Error("no cases");N(e),c.hidden=!1,c.setAttribute("data-ready",""),f.setAttribute("aria-busy","false"),f.textContent=""}catch{f.setAttribute("aria-busy","false"),f.textContent="",I.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{L()});L();
