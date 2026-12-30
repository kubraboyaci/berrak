{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],A=window.AYAR;
const MODEL={
 kare:{ad:"Kare köşe",uzun:"Kare köşe",d:"M4 4v38M4 4h38",c:"M4 38h34V4",yazi:"İki duvarın birleştiği köşeye oturur. Küçük banyoda en çok yer kazandıran düzen.",en:"Bir kenar",iki:1},
 oval:{ad:"Oval köşe",uzun:"Oval köşe",d:"M4 4v38M4 4h38",c:"M4 38h12C30 38 38 30 38 16V4",yazi:"Sivri köşesi yoktur. Kapının önünden ya da lavabonun yanından geçiş darsa rahat eder.",en:"Bir kenar",iki:1},
 surgulu:{ad:"İki duvar arası",uzun:"İki duvar arası sürgülü",d:"M4 42V4h38v38",c:"M4 30h22M20 36h22",yazi:"Üç yanı kapalı boşluklar için. Kapı yana kaydığından önünde açılma payı istemez.",en:"İki duvar arası",iki:0},
 walkin:{ad:"Kapısız",uzun:"Kapısız sabit cam",d:"M4 42V4h38",c:"M4 34h24",yazi:"Tek cam, kapı yok. Temizliği kolaydır, su sıçramaması için geniş bir duş alanı ister.",en:"Cam genişliği",iki:0}};
const PROFIL={siyah:["Mat siyah","#111214"],krom:["Krom","linear-gradient(135deg,#fdfdfd,#8d979c 48%,#eef1f2 60%,#a7b0b4)"],altin:["Altın","linear-gradient(135deg,#f0d491,#a97a2c 50%,#e3bd6c 64%,#b98a3b)"]};
const CAM={seffaf:["Şeffaf","linear-gradient(135deg,#ffffffd9 0 18%,#bfe3df66 19% 44%,#ffffffb3 45% 54%,#bfe3df59 55%)"],fume:["Füme","linear-gradient(135deg,#a39d98,#4b4643 45%,#6d6763 60%,#3a3633)"],buzlu:["Buzlu","radial-gradient(circle at 35% 30%,#fff,#cfdedd)"]};
const DERT=[["Kapı zor kayıyor","Genelde teker aşınmıştır ya da rayda kireç vardır","Önce ray temizlenir. Teker kırık ya da düzleşmişse yalnızca o değişir, kabin yerinde kalır."],
["Su sızdırıyor","Fitil sertleşmiş ya da silikon ayrılmış olabilir","Suyun kapıdan mı, alt kenardan mı geldiğine bak. Kapıdansa fitil, alttansa silikon yenilenir."],
["Kapı kapanmıyor","Mıknatıslı fitil yıpranmış ya da kapı ayarı kaymıştır","Kapı askısından ayarlanır. Mıknatıs tutmuyorsa fitil çifti birlikte değişir."],
["Cam kırıldı","Camın ölçüyle yeniden yapılması gerekir","Parçalara çıplak elle dokunma. Kalan camın ölçüsü ya da kabinin fotoğrafı fiyat vermek için yeterli başlangıçtır."],
["Kol koptu","Çoğu kol iki vidayla bağlanır","Delikler arası mesafeyi ölçüp yaz. Aynı aralıkta kol varsa cam değişmeden takılır."]];
const secim={model:"kare",profil:"siyah",cam:"seffaf"};let dert=0;
const yol=s=>`gorseller/${s.model}-${s.profil}-${s.cam}.webp`;

const dugme=(grup,k,ic,ad)=>`<label>${ic}<span>${ad}</span><input type="radio" name="${grup}" value="${k}"${secim[grup]===k?" checked":""}></label>`;
$("#s-model").innerHTML=Object.entries(MODEL).map(([k,m])=>dugme("model",k,`<svg viewBox="0 0 46 46" aria-hidden="true"><path d="${m.d}"/><path class="c" d="${m.c}"/></svg>`,m.ad)).join("");
for(const [g,L] of [["profil",PROFIL],["cam",CAM]])$("#s-"+g).innerHTML=Object.entries(L).map(([k,[ad,r]])=>dugme(g,k,`<i style="background:${r}"></i>`,ad)).join("");
const KART={kare:"kare-siyah-fume",oval:"oval-krom-seffaf",surgulu:"surgulu-altin-seffaf",walkin:"walkin-siyah-seffaf"};
$("#kartlar").innerHTML=Object.entries(MODEL).map(([k,m])=>`<article><img src="gorseller/${KART[k]}.webp" width="1280" height="960" loading="lazy" style="object-position:${k==="walkin"?42:35}% 50%" alt="${m.uzun} duşakabin"><h3>${m.uzun}</h3><p>${m.yazi}</p><button type="button" data-sec="${k}">Bu modeli seç</button></article>`).join("");
$("#dertler").innerHTML=DERT.map((d,i)=>`<button type="button" data-d="${i}">${d[0]}</button>`).join("");

/* görsel geçişi: yeni resim inmeden eskisi gitmez, geç gelen eski istek yok sayılır */
const r1=$("#resim"),r2=$("#resim2"),film=$("#film");let istek=0;
const altYaz=()=>`${PROFIL[secim.profil][0]} profilli, ${CAM[secim.cam][0].toLocaleLowerCase("tr")} camlı ${MODEL[secim.model].uzun.toLocaleLowerCase("tr")} duşakabin`;
async function goster(){
  const n=++istek,u=yol(secim),y=new Image();y.src=u;
  try{await y.decode()}catch{return}
  if(n!==istek)return;
  r2.src=u;await r2.decode().catch(()=>{});if(n!==istek)return;
  r2.classList.add("gor");film.classList.remove("gor");
  setTimeout(async()=>{if(n!==istek)return;r1.src=u;r1.alt=altYaz();await r1.decode().catch(()=>{});if(n===istek)r2.classList.remove("gor")},480);
}
const olcuOku=()=>{const m=MODEL[secim.model],v=[$("#en").value.trim()];if(m.iki)v.push($("#boy").value.trim());return v};
function olcuHata(){const v=olcuOku(),d=v.filter(Boolean);
  if(d.some(x=>!/^\d+$/.test(x)||+x<50||+x>300))return"Ölçüyü santimetre olarak, 50 ile 300 arasında yaz.";
  if(MODEL[secim.model].iki&&d.length===1)return"İki kenarı da yaz ya da ikisini de boş bırak.";return""}
const olcuYaz=()=>{const d=olcuOku().filter(Boolean);return d.length&&!olcuHata()?d.join(" x ")+" cm":""};
function yenile(resim){
  const m=MODEL[secim.model];$("#en-ad").textContent=m.en;$("#boy-et").hidden=!m.iki;$("#boy-et").style.display=m.iki?"":"none";
  $("#ozet").textContent=[m.uzun,PROFIL[secim.profil][0].toLocaleLowerCase("tr")+" profil",CAM[secim.cam][0].toLocaleLowerCase("tr")+" cam",olcuYaz()].filter(Boolean).join(", ");
  if(resim)goster();
}
$("#form").addEventListener("change",e=>{if(e.target.type==="radio"){secim[e.target.name]=e.target.value;$("#hata").textContent="";yenile(true)}});
$("#form").addEventListener("input",e=>{if(e.target.type!=="radio"){$("#hata").textContent="";yenile()}});
const fiyatMesaji=()=>`Merhaba, siteden yazıyorum. Duşakabin fiyatı almak istiyorum.\nModel: ${MODEL[secim.model].uzun}\nProfil: ${PROFIL[secim.profil][0]}\nCam: ${CAM[secim.cam][0]}\nÖlçü: ${olcuYaz()||"yerinde alınsın"}`;
$("#form").addEventListener("submit",e=>{e.preventDefault();const h=olcuHata();$("#hata").textContent=h;if(h){$("#en").focus();return}yaz(fiyatMesaji())});
$("#kartlar").addEventListener("click",e=>{const k=e.target.dataset.sec;if(!k)return;secim.model=k;const i=$(`input[name=model][value=${k}]`);i.checked=true;yenile(true);$("#sec").scrollIntoView();i.focus({preventScroll:true})});

function dertGoster(){$$("#dertler button").forEach((b,i)=>b.setAttribute("aria-pressed",i===dert));$("#d-bas").textContent=DERT[dert][1];$("#d-yazi").textContent=DERT[dert][2]}
$("#dertler").addEventListener("click",e=>{if(e.target.dataset.d){dert=+e.target.dataset.d;dertGoster()}});
$("#d-gonder").addEventListener("click",()=>yaz(`Merhaba, siteden yazıyorum. Duşakabinimde sorun var: ${DERT[dert][0].toLocaleLowerCase("tr")}. Fotoğrafını da gönderebilirim.`));

/* mesaj ve arama */
const kutu=$("#onizle");
function yaz(m){
  if(A.whatsapp){window.open(`https://wa.me/${A.whatsapp}?text=${encodeURIComponent(m)}`,"_blank","noopener");return}
  $("#o-bas").textContent="Mesaj hazır";$("#o-not").textContent="Gerçek sitede bu mesaj doğrudan işletmenin WhatsApp'ında açılır.";
  $("#o-metin").textContent=m;$("#o-metin").hidden=false;$("#o-kopya").hidden=false;$("#o-kopya").textContent="Mesajı kopyala";kutu.showModal();
}
$$("[data-wa]").forEach(a=>a.addEventListener("click",e=>{e.preventDefault();yaz(istek&&!olcuHata()?fiyatMesaji():"Merhaba, siteden yazıyorum. Ölçü için uygun bir gün ayarlamak istiyorum.")}));
$$("[data-ara]").forEach(a=>{if(A.telefon){a.href="tel:"+A.telefon.replace(/\D/g,"");if(a.classList.contains("ara")||a.classList.contains("cizgi"))a.textContent=A.telefon}
  else a.addEventListener("click",e=>{e.preventDefault();$("#o-bas").textContent="Arama düğmesi";$("#o-not").textContent="Gerçek sitede bu düğme işletmenin telefonunu doğrudan arar.";$("#o-metin").hidden=$("#o-kopya").hidden=true;kutu.showModal()})});
$("#o-kapat").addEventListener("click",()=>kutu.close());
$("#o-kopya").addEventListener("click",async e=>{const b=e.currentTarget;try{await navigator.clipboard.writeText($("#o-metin").textContent);b.textContent="Kopyalandı"}catch{getSelection().selectAllChildren($("#o-metin"));b.textContent="Metin seçildi"}});

/* işletme bilgileri */
$$("[data-ad]").forEach(x=>x.textContent=A.ad);document.title=A.ad;
for(const k of["adres","saatler","bolge"])$(`[data-${k}]`).textContent=A[k];
if(A.harita){const a=document.createElement("a");a.href=A.harita;a.textContent=A.adres;$("[data-adres]").replaceChildren(a)}
$("#serit").hidden=!A.ornek;
yenile();dertGoster();

/* açılış filmi: bir kez oynar, son karesi duran görselle aynıdır */
if(!matchMedia("(prefers-reduced-motion:reduce)").matches&&!navigator.connection?.saveData){
  const bitir=()=>film.classList.remove("gor");
  film.style.transition="none";film.poster="gorseller/acilis-ilk.webp";film.classList.add("gor");film.offsetWidth;film.style.transition="";
  film.src="gorseller/acilis.mp4";film.preload="auto";
  film.addEventListener("ended",bitir);film.addEventListener("error",bitir);
  const bekle=setTimeout(bitir,3000);               // film inmezse duran görsel görünür
  film.addEventListener("playing",()=>clearTimeout(bekle),{once:true});
  film.play().catch(bitir);
}
}
