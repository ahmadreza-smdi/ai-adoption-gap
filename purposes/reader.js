let locale = 'en';
const $ = id => document.getElementById(id);
const put = (id,text) => { $(id).textContent = text; };
const state = {geo:'PL',purpose:'MKTG_SLS',year:'2026'};
const shortcuts = [['PL','MKTG_SLS'],['AT','MKTG_SLS'],['EU27_2020','LOG'],['CZ','MKTG_SLS']];
const slugs = ['ai-real-estate-eu','ai-construction-eu','ai-transport-storage-eu'];
const translate = (s) => locale==='en' ? String(s) : String(s).replace(/[0-9]/g, c =>
    (locale==='fa'?'۰۱۲۳۴۵۶۷۸۹':'٠١٢٣٤٥٦٧٨٩')[Number(c)]).replaceAll('.','٫').replaceAll('%','٪');
function node(tag,text,cls) {
    const n=document.createElement(tag);
    if(text!==undefined)n.textContent=text;
    if(cls)n.className=cls;
    return n;
}
function options(id,values,names) {
    const el=$(id);
    el.replaceChildren(...values.map((v,i)=>new Option(names[i],v)));
    el.value=state[id];
}
function panel(w,i,small,large,gap) {
    const a=node('article');
    const title=node('h3',w.labels[7+i]);
    a.append(title);
    for(const [k,v] of [small,large].entries()){
        const group=node('div',undefined,'group');
        const label=node('span',w.labels[k+3]+' ', 'label');
        label.append(node('small',w.labels[k+5]));
        const amount=node('bdi',translate(v+'%'));
        amount.dir='ltr';
        group.append(label,amount);
        const track=node('div',undefined,'track'+(k?' large':''));
        track.setAttribute('aria-hidden','true');
        const fill=node('div');
        fill.style.width=Number(v)+'%';
        track.append(fill);
        a.append(group,track);
    }
    const lead=node('p',w.labels[Number(gap)>0?9:Number(gap)<0?10:11],'more');
    lead.append(node('span',translate(Math.abs(Number(gap)).toFixed(1))+' '+w.labels[16],'diff'));
    a.append(lead);
    return a;
}
function draw(){
    const w=data.words[locale], b=w.buttons, l=w.labels;
    const key=[state.year,state.geo,state.purpose].join('/');
    const [a,c,d,e,g,h,verdict,margin]=data.rows[key];
    const location=w.areas[data.geo.indexOf(state.geo)], task=w.tasks[data.purpose.indexOf(state.purpose)];
    put('scope',[location,task,translate(state.year)].join(' · '));
    put('outcome',l[12+['reversal','same','tie','excluded'].indexOf(verdict)]);
    const missing=verdict==='excluded';
    $('missing').hidden=!missing;
    $('panels').hidden=$('figures').hidden=missing;
    $('attention').hidden=missing||margin==='yes'||verdict==='tie';
    put('total',w.totals[state.year==='2026'?0:1]);
    $('panels').replaceChildren();
    $('exact').replaceChildren();
    if(missing)return;
    $('panels').append(panel(w,0,a,c,g),panel(w,1,d,e,h));
    const head=node('thead'),row=node('tr'),body=node('tbody');
    for (const t of b.slice(6,10)){
        const th=node('th',t);th.scope='col';row.append(th);
    }
    head.append(row);
    for (const [k,values]of [[a,c,g],[d,e,h]].entries()){
        const tr=node('tr'),th=node('th',l[k+7]);th.scope='row';tr.append(th);
        values.forEach((v,j)=>{
            const cell=node('td');
            const val=node('bdi',translate(j===2?(Number(v)>0?'+':'')+v:v+'%'));
            val.dir='ltr';cell.append(val);tr.append(cell);
        });
        body.append(tr);
    }
    $('exact').append(node('caption',w.count),head,body);
}
function refresh(){
    const w=data.words[locale],b=w.buttons,l=w.labels;
    document.documentElement.lang=locale;
    document.documentElement.dir=locale==='en'?'ltr':'rtl';
    document.title=w.title+' · Ahmadreza Samadi';
    for (const id of ['title','eyebrow','dek','decision','advice','why','notes','more','attribution'])put(id,w[id]);
    for (const [id,value] of Object.entries({place:l[0],use:l[1],period:l[2],missing:w.no,attention:w.warn,
        numbers:b[5],cases:b[0],separate:w.scope,source:w.links[0],method:w.links[1],print:b[10],credits:w.links[3]}))put(id,value);
    options('geo',data.geo,w.areas);
    options('purpose',data.purpose,w.tasks);
    options('year',['2026','2025'],['2026','2025'].map(translate));
    document.querySelector('.nav').setAttribute('aria-label',w.links[2]);
    for (const lang of document.querySelectorAll('[data-lang]'))lang.setAttribute('aria-pressed',String(lang.dataset.lang===locale));
    $('links').replaceChildren(...slugs.map((slug,k)=>{
        const link=node('a',w.sectors[k]);
        link.href='https://a-samadi.com/'+(locale==='en'?'':locale+'/')+'studies/'+slug+'/';
        return link;
    }));
    $('examples').replaceChildren(...shortcuts.map(([geo,purpose],i)=>{
        const btn=node('button',b[i+1]);
        btn.onclick=()=>{
            Object.assign(state,{geo,purpose,year:'2026'});
            for(const [id,value]of Object.entries(state))$(id).value=value;
            draw();
            $('geo').focus();
            $('geo').scrollIntoView({block:'center'});
        };
        return btn;
    }));
    draw();
}
for(const btn of document.querySelectorAll('[data-lang]'))btn.onclick=()=>{locale=btn.dataset.lang;refresh();};
for(const id of Object.keys(state))$(id).onchange=()=>{state[id]=$(id).value;draw();};
$('print').onclick=()=>window.print();
refresh();
