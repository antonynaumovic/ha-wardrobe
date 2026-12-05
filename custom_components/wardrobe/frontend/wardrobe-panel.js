var D=globalThis,B=D.ShadowRoot&&(D.ShadyCSS===void 0||D.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,V=Symbol(),mt=new WeakMap,k=class{constructor(e,t,i){if(this._$cssResult$=!0,i!==V)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o,t=this.t;if(B&&e===void 0){let i=t!==void 0&&t.length===1;i&&(e=mt.get(t)),e===void 0&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),i&&mt.set(t,e))}return e}toString(){return this.cssText}},gt=a=>new k(typeof a=="string"?a:a+"",void 0,V),m=(a,...e)=>{let t=a.length===1?a[0]:e.reduce((i,s,r)=>i+(o=>{if(o._$cssResult$===!0)return o.cssText;if(typeof o=="number")return o;throw Error("Value passed to 'css' function must be a 'css' function result: "+o+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(s)+a[r+1],a[0]);return new k(t,a,V)},ft=(a,e)=>{if(B)a.adoptedStyleSheets=e.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet);else for(let t of e){let i=document.createElement("style"),s=D.litNonce;s!==void 0&&i.setAttribute("nonce",s),i.textContent=t.cssText,a.appendChild(i)}},G=B?a=>a:a=>a instanceof CSSStyleSheet?(e=>{let t="";for(let i of e.cssRules)t+=i.cssText;return gt(t)})(a):a;var{is:Ht,defineProperty:Ot,getOwnPropertyDescriptor:Ut,getOwnPropertyNames:Dt,getOwnPropertySymbols:Bt,getPrototypeOf:zt}=Object,z=globalThis,bt=z.trustedTypes,Ft=bt?bt.emptyScript:"",jt=z.reactiveElementPolyfillSupport,I=(a,e)=>a,J={toAttribute(a,e){switch(e){case Boolean:a=a?Ft:null;break;case Object:case Array:a=a==null?a:JSON.stringify(a)}return a},fromAttribute(a,e){let t=a;switch(e){case Boolean:t=a!==null;break;case Number:t=a===null?null:Number(a);break;case Object:case Array:try{t=JSON.parse(a)}catch{t=null}}return t}},yt=(a,e)=>!Ht(a,e),vt={attribute:!0,type:String,converter:J,reflect:!1,useDefault:!1,hasChanged:yt};Symbol.metadata??=Symbol("metadata"),z.litPropertyMetadata??=new WeakMap;var $=class extends HTMLElement{static addInitializer(e){this._$Ei(),(this.l??=[]).push(e)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(e,t=vt){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(e)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(e,t),!t.noAccessor){let i=Symbol(),s=this.getPropertyDescriptor(e,i,t);s!==void 0&&Ot(this.prototype,e,s)}}static getPropertyDescriptor(e,t,i){let{get:s,set:r}=Ut(this.prototype,e)??{get(){return this[t]},set(o){this[t]=o}};return{get:s,set(o){let n=s?.call(this);r?.call(this,o),this.requestUpdate(e,n,i)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){return this.elementProperties.get(e)??vt}static _$Ei(){if(this.hasOwnProperty(I("elementProperties")))return;let e=zt(this);e.finalize(),e.l!==void 0&&(this.l=[...e.l]),this.elementProperties=new Map(e.elementProperties)}static finalize(){if(this.hasOwnProperty(I("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(I("properties"))){let t=this.properties,i=[...Dt(t),...Bt(t)];for(let s of i)this.createProperty(s,t[s])}let e=this[Symbol.metadata];if(e!==null){let t=litPropertyMetadata.get(e);if(t!==void 0)for(let[i,s]of t)this.elementProperties.set(i,s)}this._$Eh=new Map;for(let[t,i]of this.elementProperties){let s=this._$Eu(t,i);s!==void 0&&this._$Eh.set(s,t)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(e){let t=[];if(Array.isArray(e)){let i=new Set(e.flat(1/0).reverse());for(let s of i)t.unshift(G(s))}else e!==void 0&&t.push(G(e));return t}static _$Eu(e,t){let i=t.attribute;return i===!1?void 0:typeof i=="string"?i:typeof e=="string"?e.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(e=>this.enableUpdating=e),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(e=>e(this))}addController(e){(this._$EO??=new Set).add(e),this.renderRoot!==void 0&&this.isConnected&&e.hostConnected?.()}removeController(e){this._$EO?.delete(e)}_$E_(){let e=new Map,t=this.constructor.elementProperties;for(let i of t.keys())this.hasOwnProperty(i)&&(e.set(i,this[i]),delete this[i]);e.size>0&&(this._$Ep=e)}createRenderRoot(){let e=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return ft(e,this.constructor.elementStyles),e}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(e=>e.hostConnected?.())}enableUpdating(e){}disconnectedCallback(){this._$EO?.forEach(e=>e.hostDisconnected?.())}attributeChangedCallback(e,t,i){this._$AK(e,i)}_$ET(e,t){let i=this.constructor.elementProperties.get(e),s=this.constructor._$Eu(e,i);if(s!==void 0&&i.reflect===!0){let r=(i.converter?.toAttribute!==void 0?i.converter:J).toAttribute(t,i.type);this._$Em=e,r==null?this.removeAttribute(s):this.setAttribute(s,r),this._$Em=null}}_$AK(e,t){let i=this.constructor,s=i._$Eh.get(e);if(s!==void 0&&this._$Em!==s){let r=i.getPropertyOptions(s),o=typeof r.converter=="function"?{fromAttribute:r.converter}:r.converter?.fromAttribute!==void 0?r.converter:J;this._$Em=s;let n=o.fromAttribute(t,r.type);this[s]=n??this._$Ej?.get(s)??n,this._$Em=null}}requestUpdate(e,t,i,s=!1,r){if(e!==void 0){let o=this.constructor;if(s===!1&&(r=this[e]),i??=o.getPropertyOptions(e),!((i.hasChanged??yt)(r,t)||i.useDefault&&i.reflect&&r===this._$Ej?.get(e)&&!this.hasAttribute(o._$Eu(e,i))))return;this.C(e,t,i)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(e,t,{useDefault:i,reflect:s,wrapped:r},o){i&&!(this._$Ej??=new Map).has(e)&&(this._$Ej.set(e,o??t??this[e]),r!==!0||o!==void 0)||(this._$AL.has(e)||(this.hasUpdated||i||(t=void 0),this._$AL.set(e,t)),s===!0&&this._$Em!==e&&(this._$Eq??=new Set).add(e))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(t){Promise.reject(t)}let e=this.scheduleUpdate();return e!=null&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[s,r]of this._$Ep)this[s]=r;this._$Ep=void 0}let i=this.constructor.elementProperties;if(i.size>0)for(let[s,r]of i){let{wrapped:o}=r,n=this[s];o!==!0||this._$AL.has(s)||n===void 0||this.C(s,void 0,r,n)}}let e=!1,t=this._$AL;try{e=this.shouldUpdate(t),e?(this.willUpdate(t),this._$EO?.forEach(i=>i.hostUpdate?.()),this.update(t)):this._$EM()}catch(i){throw e=!1,this._$EM(),i}e&&this._$AE(t)}willUpdate(e){}_$AE(e){this._$EO?.forEach(t=>t.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(e){return!0}update(e){this._$Eq&&=this._$Eq.forEach(t=>this._$ET(t,this[t])),this._$EM()}updated(e){}firstUpdated(e){}};$.elementStyles=[],$.shadowRootOptions={mode:"open"},$[I("elementProperties")]=new Map,$[I("finalized")]=new Map,jt?.({ReactiveElement:$}),(z.reactiveElementVersions??=[]).push("2.1.2");var it=globalThis,$t=a=>a,F=it.trustedTypes,_t=F?F.createPolicy("lit-html",{createHTML:a=>a}):void 0,Lt="$lit$",w=`lit$${Math.random().toFixed(9).slice(2)}$`,Tt="?"+w,Kt=`<${Tt}>`,S=document,N=()=>S.createComment(""),M=a=>a===null||typeof a!="object"&&typeof a!="function",st=Array.isArray,Wt=a=>st(a)||typeof a?.[Symbol.iterator]=="function",Z=`[ 	
\f\r]`,R=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,xt=/-->/g,wt=/>/g,E=RegExp(`>|${Z}(?:([^\\s"'>=/]+)(${Z}*=${Z}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),Et=/'/g,At=/"/g,Pt=/^(?:script|style|textarea|title)$/i,rt=a=>(e,...t)=>({_$litType$:a,strings:e,values:t}),l=rt(1),se=rt(2),re=rt(3),L=Symbol.for("lit-noChange"),c=Symbol.for("lit-nothing"),St=new WeakMap,A=S.createTreeWalker(S,129);function Ct(a,e){if(!st(a)||!a.hasOwnProperty("raw"))throw Error("invalid template strings array");return _t!==void 0?_t.createHTML(e):e}var qt=(a,e)=>{let t=a.length-1,i=[],s,r=e===2?"<svg>":e===3?"<math>":"",o=R;for(let n=0;n<t;n++){let d=a[n],p,u,h=-1,y=0;for(;y<d.length&&(o.lastIndex=y,u=o.exec(d),u!==null);)y=o.lastIndex,o===R?u[1]==="!--"?o=xt:u[1]!==void 0?o=wt:u[2]!==void 0?(Pt.test(u[2])&&(s=RegExp("</"+u[2],"g")),o=E):u[3]!==void 0&&(o=E):o===E?u[0]===">"?(o=s??R,h=-1):u[1]===void 0?h=-2:(h=o.lastIndex-u[2].length,p=u[1],o=u[3]===void 0?E:u[3]==='"'?At:Et):o===At||o===Et?o=E:o===xt||o===wt?o=R:(o=E,s=void 0);let x=o===E&&a[n+1].startsWith("/>")?" ":"";r+=o===R?d+Kt:h>=0?(i.push(p),d.slice(0,h)+Lt+d.slice(h)+w+x):d+w+(h===-2?n:x)}return[Ct(a,r+(a[t]||"<?>")+(e===2?"</svg>":e===3?"</math>":"")),i]},H=class a{constructor({strings:e,_$litType$:t},i){let s;this.parts=[];let r=0,o=0,n=e.length-1,d=this.parts,[p,u]=qt(e,t);if(this.el=a.createElement(p,i),A.currentNode=this.el.content,t===2||t===3){let h=this.el.content.firstChild;h.replaceWith(...h.childNodes)}for(;(s=A.nextNode())!==null&&d.length<n;){if(s.nodeType===1){if(s.hasAttributes())for(let h of s.getAttributeNames())if(h.endsWith(Lt)){let y=u[o++],x=s.getAttribute(h).split(w),U=/([.?@])?(.*)/.exec(y);d.push({type:1,index:r,name:U[2],strings:x,ctor:U[1]==="."?X:U[1]==="?"?Q:U[1]==="@"?tt:C}),s.removeAttribute(h)}else h.startsWith(w)&&(d.push({type:6,index:r}),s.removeAttribute(h));if(Pt.test(s.tagName)){let h=s.textContent.split(w),y=h.length-1;if(y>0){s.textContent=F?F.emptyScript:"";for(let x=0;x<y;x++)s.append(h[x],N()),A.nextNode(),d.push({type:2,index:++r});s.append(h[y],N())}}}else if(s.nodeType===8)if(s.data===Tt)d.push({type:2,index:r});else{let h=-1;for(;(h=s.data.indexOf(w,h+1))!==-1;)d.push({type:7,index:r}),h+=w.length-1}r++}}static createElement(e,t){let i=S.createElement("template");return i.innerHTML=e,i}};function P(a,e,t=a,i){if(e===L)return e;let s=i!==void 0?t._$Co?.[i]:t._$Cl,r=M(e)?void 0:e._$litDirective$;return s?.constructor!==r&&(s?._$AO?.(!1),r===void 0?s=void 0:(s=new r(a),s._$AT(a,t,i)),i!==void 0?(t._$Co??=[])[i]=s:t._$Cl=s),s!==void 0&&(e=P(a,s._$AS(a,e.values),s,i)),e}var Y=class{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){let{el:{content:t},parts:i}=this._$AD,s=(e?.creationScope??S).importNode(t,!0);A.currentNode=s;let r=A.nextNode(),o=0,n=0,d=i[0];for(;d!==void 0;){if(o===d.index){let p;d.type===2?p=new O(r,r.nextSibling,this,e):d.type===1?p=new d.ctor(r,d.name,d.strings,this,e):d.type===6&&(p=new et(r,this,e)),this._$AV.push(p),d=i[++n]}o!==d?.index&&(r=A.nextNode(),o++)}return A.currentNode=S,s}p(e){let t=0;for(let i of this._$AV)i!==void 0&&(i.strings!==void 0?(i._$AI(e,i,t),t+=i.strings.length-2):i._$AI(e[t])),t++}},O=class a{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(e,t,i,s){this.type=2,this._$AH=c,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=i,this.options=s,this._$Cv=s?.isConnected??!0}get parentNode(){let e=this._$AA.parentNode,t=this._$AM;return t!==void 0&&e?.nodeType===11&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=P(this,e,t),M(e)?e===c||e==null||e===""?(this._$AH!==c&&this._$AR(),this._$AH=c):e!==this._$AH&&e!==L&&this._(e):e._$litType$!==void 0?this.$(e):e.nodeType!==void 0?this.T(e):Wt(e)?this.k(e):this._(e)}O(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}T(e){this._$AH!==e&&(this._$AR(),this._$AH=this.O(e))}_(e){this._$AH!==c&&M(this._$AH)?this._$AA.nextSibling.data=e:this.T(S.createTextNode(e)),this._$AH=e}$(e){let{values:t,_$litType$:i}=e,s=typeof i=="number"?this._$AC(e):(i.el===void 0&&(i.el=H.createElement(Ct(i.h,i.h[0]),this.options)),i);if(this._$AH?._$AD===s)this._$AH.p(t);else{let r=new Y(s,this),o=r.u(this.options);r.p(t),this.T(o),this._$AH=r}}_$AC(e){let t=St.get(e.strings);return t===void 0&&St.set(e.strings,t=new H(e)),t}k(e){st(this._$AH)||(this._$AH=[],this._$AR());let t=this._$AH,i,s=0;for(let r of e)s===t.length?t.push(i=new a(this.O(N()),this.O(N()),this,this.options)):i=t[s],i._$AI(r),s++;s<t.length&&(this._$AR(i&&i._$AB.nextSibling,s),t.length=s)}_$AR(e=this._$AA.nextSibling,t){for(this._$AP?.(!1,!0,t);e!==this._$AB;){let i=$t(e).nextSibling;$t(e).remove(),e=i}}setConnected(e){this._$AM===void 0&&(this._$Cv=e,this._$AP?.(e))}},C=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(e,t,i,s,r){this.type=1,this._$AH=c,this._$AN=void 0,this.element=e,this.name=t,this._$AM=s,this.options=r,i.length>2||i[0]!==""||i[1]!==""?(this._$AH=Array(i.length-1).fill(new String),this.strings=i):this._$AH=c}_$AI(e,t=this,i,s){let r=this.strings,o=!1;if(r===void 0)e=P(this,e,t,0),o=!M(e)||e!==this._$AH&&e!==L,o&&(this._$AH=e);else{let n=e,d,p;for(e=r[0],d=0;d<r.length-1;d++)p=P(this,n[i+d],t,d),p===L&&(p=this._$AH[d]),o||=!M(p)||p!==this._$AH[d],p===c?e=c:e!==c&&(e+=(p??"")+r[d+1]),this._$AH[d]=p}o&&!s&&this.j(e)}j(e){e===c?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,e??"")}},X=class extends C{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===c?void 0:e}},Q=class extends C{constructor(){super(...arguments),this.type=4}j(e){this.element.toggleAttribute(this.name,!!e&&e!==c)}},tt=class extends C{constructor(e,t,i,s,r){super(e,t,i,s,r),this.type=5}_$AI(e,t=this){if((e=P(this,e,t,0)??c)===L)return;let i=this._$AH,s=e===c&&i!==c||e.capture!==i.capture||e.once!==i.once||e.passive!==i.passive,r=e!==c&&(i===c||s);s&&this.element.removeEventListener(this.name,this,i),r&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,e):this._$AH.handleEvent(e)}},et=class{constructor(e,t,i){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=i}get _$AU(){return this._$AM._$AU}_$AI(e){P(this,e)}};var Vt=it.litHtmlPolyfillSupport;Vt?.(H,O),(it.litHtmlVersions??=[]).push("3.3.3");var kt=(a,e,t)=>{let i=t?.renderBefore??e,s=i._$litPart$;if(s===void 0){let r=t?.renderBefore??null;i._$litPart$=s=new O(e.insertBefore(N(),r),r,void 0,t??{})}return s._$AI(a),s};var ot=globalThis,f=class extends ${constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let e=super.createRenderRoot();return this.renderOptions.renderBefore??=e.firstChild,e}update(e){let t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=kt(t,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return L}};f._$litElement$=!0,f.finalized=!0,ot.litElementHydrateSupport?.({LitElement:f});var Gt=ot.litElementPolyfillSupport;Gt?.({LitElement:f});(ot.litElementVersions??=[]).push("4.2.2");var It="/api/wardrobe/photos";var j=class{constructor(e){this.hass=e;this.signed=new Map}subscribe(e){return this.hass().connection.subscribeMessage(e,{type:"wardrobe/subscribe"})}call(e,t){return this.hass().callWS({type:`wardrobe/${e}`,...t})}addItem(e,t){return this.call("item/add",{location_id:e,fields:t})}updateItem(e,t){return this.call("item/update",{item_id:e,changes:t})}moveItem(e,t){return this.call("item/move",{item_id:e,location_id:t})}retireItem(e){return this.call("item/retire",{item_id:e})}unretireItem(e,t){return this.call("item/unretire",{item_id:e,location_id:t})}deleteItem(e){return this.call("item/delete",{item_id:e})}addLocation(e,t,i){return this.call("location/add",{name:e,kind:t,area_id:i})}updateLocation(e,t){return this.call("location/update",{location_id:e,changes:t})}deleteLocation(e){return this.call("location/delete",{location_id:e})}async moveAll(e,t){await this.hass().callService("wardrobe","move_all",{from_location:e,to_location:t})}addListEntry(e,t,i=null){return this.call("list/add",{list:e,name:t,parent_id:i})}renameListEntry(e,t,i){return this.call("list/rename",{list:e,entry_id:t,name:i})}deleteListEntry(e,t){return this.call("list/delete",{list:e,entry_id:t})}mergeListEntry(e,t,i){return this.call("list/merge",{list:e,source_id:t,target_id:i})}uploadPhoto(e){let t=new FormData;return t.append("file",e),this.photoRequest({method:"POST",body:t})}downloadPhoto(e){return this.photoRequest({method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({url:e})})}async photoRequest(e){let t=await this.hass().fetchWithAuth(It,e),i=await t.json().catch(()=>({}));if(!t.ok)throw{...i,translation_domain:i.translation_key?"wardrobe":void 0};return i.photo_id}async photoUrl(e,t){let i=`${It}/${e}${t?"?size=thumb":""}`,s=this.signed.get(i);if(s&&Date.now()-s.at<432e5)return s.path;let r=await this.hass().callWS({type:"auth/sign_path",path:i,expires:86400});return this.signed.set(i,{path:r.path,at:Date.now()}),r.path}};var T={beige:"#d9c8a9",black:"#1b1b1b",blue:"#2f5fb3",brown:"#6b4226",burgundy:"#7a1f2b",camel:"#c19a6b",charcoal:"#3b3f44",cream:"#f3ead3",gold:"#c9a227",green:"#2e7d32",grey:"#8c8c8c",light_blue:"#9cc7ef",navy:"#1f2a4d",olive:"#6b6f2a",orange:"#e07b24",pink:"#e89ab6",purple:"#6a3d9a",red:"#c62828",silver:"#c0c0c0",teal:"#00897b",white:"#ffffff",yellow:"#f2cf3b"};function _(a){let e=a.replace(/_/g," ");return e.charAt(0).toUpperCase()+e.slice(1)}function Rt(a,e){return new Date(a).toLocaleString(e,{dateStyle:"medium",timeStyle:"short"})}function K(a,e){let t=e;if(t?.translation_key){let i=t.translation_domain??"wardrobe",s=a.localize(`component.${i}.exceptions.${t.translation_key}.message`,t.translation_placeholders??t.placeholders);if(s)return s}return t?.message??String(e)}var v=m`
  :host {
    color: var(--primary-text-color);
    font-family: var(--ha-font-family-body, Roboto, sans-serif);
  }
  button,
  input,
  select,
  textarea {
    font: inherit;
    color: inherit;
  }
  input,
  select,
  textarea {
    box-sizing: border-box;
    min-height: 40px;
    padding: 6px 10px;
    border: 1px solid var(--divider-color);
    border-radius: 8px;
    background: var(--card-background-color, var(--primary-background-color));
  }
  input:focus,
  select:focus,
  textarea:focus {
    outline: 2px solid var(--primary-color);
    outline-offset: -1px;
  }
  button {
    min-height: 36px;
    padding: 0 14px;
    border: 1px solid var(--divider-color);
    border-radius: 18px;
    background: transparent;
    cursor: pointer;
  }
  button:hover:not(:disabled) {
    background: var(--secondary-background-color);
  }
  button:disabled {
    opacity: 0.5;
    cursor: default;
  }
  button.primary {
    border-color: var(--primary-color);
    background: var(--primary-color);
    color: var(--text-primary-color, #fff);
  }
  button.primary:hover:not(:disabled) {
    background: var(--primary-color);
    filter: brightness(1.1);
  }
  button.danger {
    border-color: var(--error-color);
    color: var(--error-color);
  }
  .card {
    border-radius: var(--ha-card-border-radius, 12px);
    background: var(--card-background-color);
    box-shadow: var(--ha-card-box-shadow, none);
    border: 1px solid var(--ha-card-border-color, var(--divider-color));
  }
  .muted {
    color: var(--secondary-text-color);
  }
  .error {
    color: var(--error-color);
  }
  .row {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }
  .swatch {
    display: inline-block;
    width: 14px;
    height: 14px;
    border-radius: 50%;
    border: 1px solid var(--divider-color);
    vertical-align: middle;
  }
  .field {
    display: flex;
    flex-direction: column;
    gap: 4px;
    font-size: 0.875rem;
    color: var(--secondary-text-color);
  }
  label.field > input,
  label.field > select,
  label.field > textarea {
    color: var(--primary-text-color);
    font-size: 1rem;
  }
`;var W="wardrobe-error",g=class extends f{constructor(){super(...arguments);this.narrow=!1}static{this.properties={hass:{attribute:!1},api:{attribute:!1},catalogue:{attribute:!1},narrow:{type:Boolean}}}async run(t){try{return await t()}catch(i){this.dispatchEvent(new CustomEvent(W,{detail:K(this.hass,i),bubbles:!0,composed:!0}));return}}entryName(t,i){return i?this.catalogue.lists[t].find(s=>s.id===i)?.name:void 0}locationName(t){return t?this.catalogue.locations.find(i=>i.id===t)?.name:void 0}get sortedLocations(){return[...this.catalogue.locations].sort((t,i)=>t.name.localeCompare(i.name))}get people(){return Object.values(this.hass.states).filter(t=>t.entity_id.startsWith("person.")).map(t=>({id:t.entity_id,name:String(t.attributes.friendly_name??t.entity_id)})).sort((t,i)=>t.name.localeCompare(i.name))}personName(t){if(!t)return;let i=this.hass.states[t];return i?String(i.attributes.friendly_name??t):t}};function b(a){return[...a].sort((e,t)=>e.name.localeCompare(t.name))}var Jt="M12 4a2.5 2.5 0 0 0-2.5 2.5h1.5a1 1 0 1 1 1.6.8c-.9.6-1.35 1.2-1.35 2.2v.4L2.7 15.2A1.5 1.5 0 0 0 3.5 18h17a1.5 1.5 0 0 0 .8-2.8l-8.55-5.3v-.4c0-.4.2-.7.75-1.1A2.5 2.5 0 0 0 12 4Zm0 7.2 7.6 4.8H4.4Z",at=class extends f{constructor(){super(...arguments);this.photoId=null;this.colour="grey";this.full=!1}static{this.properties={api:{attribute:!1},photoId:{attribute:!1},colour:{attribute:!1},full:{type:Boolean},src:{state:!0}}}updated(t){(t.has("photoId")||t.has("api"))&&this.load()}async load(){let t=this.photoId;if(this.src=void 0,!(!t||!this.api))try{let i=await this.api.photoUrl(t,!this.full);t===this.photoId&&(this.src=i)}catch{}}render(){if(this.src)return l`<img src=${this.src} alt="" loading="lazy" />`;let t=T[this.colour]??T.grey;return l`<div class="placeholder" style="--swatch: ${t}">
      ${this.photoId?c:l`<svg viewBox="0 0 24 24" aria-hidden="true"><path d=${Jt}></path></svg>`}
    </div>`}static{this.styles=m`
    :host {
      display: block;
      overflow: hidden;
      background: var(--secondary-background-color);
    }
    img {
      display: block;
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
    .placeholder {
      display: flex;
      width: 100%;
      height: 100%;
      align-items: center;
      justify-content: center;
      background: linear-gradient(135deg, var(--swatch) 0 100%);
      opacity: 0.85;
    }
    svg {
      width: 40%;
      height: 40%;
      fill: rgba(255, 255, 255, 0.85);
      filter: drop-shadow(0 0 1px rgba(0, 0, 0, 0.6));
    }
  `}};customElements.define("wardrobe-photo",at);var nt={name:null,type_id:"",subtype_id:null,owner:null,main_colour:"",accent_colours:[],pattern_id:null,fit_id:null,size:null,photo:null,location_id:""},Nt=["name","type_id","subtype_id","owner","main_colour","accent_colours","pattern_id","fit_id","size","photo"],lt=class extends g{constructor(){super(...arguments);this.item=null;this.draft={...nt};this.busy=!1;this.photoBusy=!1;this.photoUrl=""}static{this.properties={...g.properties,item:{state:!0},draft:{state:!0},busy:{state:!0},photoBusy:{state:!0},photoUrl:{state:!0}}}get dialog(){return this.renderRoot.querySelector("dialog")}async open(t,i=""){this.item=t,this.draft=t?{...nt,...Object.fromEntries(Nt.map(s=>[s,t[s]])),location_id:t.location_id??""}:{...nt,location_id:i||this.defaultLocationId},this.photoUrl="",await this.updateComplete,this.dialog?.showModal()}get defaultLocationId(){let t=["wardrobe","drawer","shelf"],i=this.sortedLocations;return(i.find(s=>t.includes(s.kind))??i[0])?.id??""}close(){this.dialog?.close()}set(t,i){this.draft={...this.draft,[t]:i}}setType(t){let i=this.catalogue.lists.subtype.find(s=>s.id===this.draft.subtype_id);this.draft={...this.draft,type_id:t,subtype_id:i?.parent_id===t?this.draft.subtype_id:null}}toggleAccent(t){let i=this.draft.accent_colours;this.set("accent_colours",i.includes(t)?i.filter(s=>s!==t):[...i,t])}async addPhoto(t){this.photoBusy=!0;let i=await this.run(t);this.photoBusy=!1,i&&(this.set("photo",i),this.photoUrl="")}onFile(t){let i=t.target,s=i.files?.[0];i.value="",s&&this.addPhoto(()=>this.api.uploadPhoto(s))}onPaste(t){let i=[...t.clipboardData?.files??[]].find(s=>s.type.startsWith("image/"));i&&(t.preventDefault(),this.addPhoto(()=>this.api.uploadPhoto(i)))}get changes(){let t={};for(let i of Nt){let s=this.item?this.item[i]:void 0,r=this.draft[i];JSON.stringify(s)!==JSON.stringify(r)&&(t[i]=r)}return t}async save(t){t.preventDefault(),this.busy=!0;let i={...this.draft,name:this.draft.name?.trim()||null,size:this.draft.size?.trim()||null};this.draft=i;let s=this.item,r=await this.run(async()=>{if(!s){let{location_id:n,...d}=i;return await this.api.addItem(n,d),!0}let o=this.changes;return Object.keys(o).length&&await this.api.updateItem(s.id,o),s.retired?i.location_id&&await this.api.unretireItem(s.id,i.location_id):i.location_id!==s.location_id&&await this.api.moveItem(s.id,i.location_id),!0});this.busy=!1,r&&this.close()}async retire(){this.item&&await this.run(()=>this.api.retireItem(this.item.id))&&this.close()}async deleteItem(){let t=this.item;!t||!confirm(`Delete ${t.display_name} for good? Retire it instead to keep its details.`)||await this.run(()=>this.api.deleteItem(t.id))!==void 0&&this.close()}colourButton(t,i,s){return l`<button
      type="button"
      class="colour ${i?"selected":""}"
      title=${_(t)}
      aria-label=${_(t)}
      aria-pressed=${i}
      style="--swatch: ${T[t]}"
      @click=${s}
    ></button>`}optionalSelect(t,i,s,r="\u2014"){return l`<select @change=${o=>s(o.target.value||null)}>
      <option value="" ?selected=${!t}>${r}</option>
      ${i.map(o=>l`<option value=${o.id} ?selected=${o.id===t}>${o.name}</option>`)}
    </select>`}renderPhoto(){let t=this.draft;return l`<section class="photo">
      <wardrobe-photo full .api=${this.api} .photoId=${t.photo} .colour=${t.main_colour||"grey"}></wardrobe-photo>
      <div class="photo-actions">
        <label class="upload">
          <input type="file" accept="image/*" @change=${this.onFile} ?disabled=${this.photoBusy} />
          <span>${t.photo?"Replace photo":"Add photo"}</span>
        </label>
        <div class="row url">
          <input
            type="url"
            placeholder="…or a web address"
            .value=${this.photoUrl}
            @input=${i=>this.photoUrl=i.target.value}
          />
          <button
            type="button"
            ?disabled=${!this.photoUrl||this.photoBusy}
            @click=${()=>this.addPhoto(()=>this.api.downloadPhoto(this.photoUrl))}
          >
            Fetch
          </button>
        </div>
        <span class="muted hint">${this.photoBusy?"Adding photo\u2026":"You can also paste a picture here."}</span>
        ${t.photo?l`<button type="button" class="link" @click=${()=>this.set("photo",null)}>Remove photo</button>`:c}
      </div>
    </section>`}render(){let t=this.draft,i=this.item,s=this.catalogue?.lists;if(!s)return l`<dialog></dialog>`;let r=b(s.subtype.filter(n=>n.parent_id===t.type_id)),o=!!(t.type_id&&t.main_colour&&(i?.retired||t.location_id));return l`<dialog @paste=${this.onPaste} @close=${()=>this.item=null}>
      <form @submit=${this.save}>
        <header>
          <h2>${i?i.display_name:"Add item"}</h2>
          ${i?l`<span class="muted">
                ${i.retired?"Retired":`Moved ${Rt(i.last_moved,navigator.language)}`}
              </span>`:c}
        </header>
        <div class="body">
          ${this.renderPhoto()}
          <div class="fields">
            <label class="field">
              Name
              <input
                .value=${t.name??""}
                placeholder=${i&&!i.name?i.display_name:"Leave empty to name it from its colour and type"}
                @input=${n=>this.set("name",n.target.value)}
              />
            </label>
            <div class="pair">
              <label class="field">
                Type
                <select required @change=${n=>this.setType(n.target.value)}>
                  <option value="" ?selected=${!t.type_id} disabled>Choose…</option>
                  ${b(s.type).map(n=>l`<option value=${n.id} ?selected=${n.id===t.type_id}>${n.name}</option>`)}
                </select>
              </label>
              <label class="field">
                Subtype
                ${this.optionalSelect(t.subtype_id,r,n=>this.set("subtype_id",n))}
              </label>
            </div>
            <div class="field">
              Main colour
              <div class="colours">
                ${this.catalogue.colours.map(n=>this.colourButton(n,t.main_colour===n,()=>this.set("main_colour",n)))}
              </div>
            </div>
            <div class="field">
              Accent colours
              <div class="colours">
                ${this.catalogue.colours.map(n=>this.colourButton(n,t.accent_colours.includes(n),()=>this.toggleAccent(n)))}
              </div>
            </div>
            <div class="pair">
              <label class="field">
                Pattern
                ${this.optionalSelect(t.pattern_id,b(s.pattern),n=>this.set("pattern_id",n),"Plain")}
              </label>
              <label class="field">
                Fit ${this.optionalSelect(t.fit_id,b(s.fit),n=>this.set("fit_id",n))}
              </label>
            </div>
            <div class="pair">
              <label class="field">
                Size
                <input
                  .value=${t.size??""}
                  @input=${n=>this.set("size",n.target.value)}
                />
              </label>
              <label class="field">
                Owner
                ${this.optionalSelect(t.owner,this.people,n=>this.set("owner",n),"Anyone")}
              </label>
            </div>
            <label class="field">
              ${i?.retired?"Bring back to":"Location"}
              ${this.optionalSelect(t.location_id||null,this.sortedLocations,n=>this.set("location_id",n??""),i?.retired?"Keep retired":"Choose\u2026")}
            </label>
          </div>
        </div>
        <footer>
          ${i&&!i.retired?l`<button type="button" @click=${this.retire} ?disabled=${this.busy}>Retire</button>`:c}
          ${i?l`<button type="button" class="danger" @click=${this.deleteItem} ?disabled=${this.busy}>Delete</button>`:c}
          <span class="spacer"></span>
          <button type="button" @click=${this.close}>Cancel</button>
          <button type="submit" class="primary" ?disabled=${!o||this.busy||this.photoBusy}>
            ${i?"Save":"Add"}
          </button>
        </footer>
      </form>
    </dialog>`}static{this.styles=[v,m`
      dialog {
        width: min(860px, calc(100vw - 24px));
        max-height: calc(100vh - 24px);
        padding: 0;
        border: none;
        border-radius: var(--ha-dialog-border-radius, 24px);
        background: var(--card-background-color);
        color: var(--primary-text-color);
      }
      dialog::backdrop {
        background: rgba(0, 0, 0, 0.5);
      }
      form {
        display: flex;
        flex-direction: column;
        max-height: calc(100vh - 24px);
      }
      header {
        padding: 20px 24px 8px;
      }
      h2 {
        margin: 0;
        font-size: 1.4rem;
        font-weight: 400;
      }
      .body {
        display: grid;
        grid-template-columns: 260px 1fr;
        gap: 24px;
        padding: 8px 24px 16px;
        overflow: auto;
      }
      .fields {
        display: flex;
        flex-direction: column;
        gap: 14px;
      }
      .pair {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
      }
      .photo wardrobe-photo {
        aspect-ratio: 3 / 4;
        border-radius: 12px;
      }
      .photo-actions {
        display: flex;
        flex-direction: column;
        gap: 8px;
        margin-top: 10px;
      }
      .upload {
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 36px;
        border-radius: 18px;
        border: 1px solid var(--primary-color);
        color: var(--primary-color);
        cursor: pointer;
      }
      .upload input {
        position: absolute;
        inset: 0;
        opacity: 0;
        cursor: pointer;
      }
      .url input {
        flex: 1;
        min-width: 0;
      }
      .hint {
        font-size: 0.8rem;
      }
      button.link {
        align-self: flex-start;
        border: none;
        padding: 0;
        min-height: 0;
        color: var(--primary-color);
        background: none;
      }
      .colours {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
      }
      button.colour {
        width: 28px;
        min-height: 28px;
        height: 28px;
        padding: 0;
        border-radius: 50%;
        border: 1px solid var(--divider-color);
        background: var(--swatch);
      }
      button.colour:hover:not(:disabled) {
        background: var(--swatch);
        transform: scale(1.1);
      }
      button.colour.selected {
        outline: 3px solid var(--primary-color);
        outline-offset: 2px;
      }
      footer {
        display: flex;
        gap: 8px;
        padding: 12px 24px 20px;
        border-top: 1px solid var(--divider-color);
      }
      .spacer {
        flex: 1;
      }
      @media (max-width: 640px) {
        .body {
          grid-template-columns: 1fr;
        }
        .photo wardrobe-photo {
          aspect-ratio: 4 / 3;
        }
        .pair {
          grid-template-columns: 1fr;
        }
      }
    `]}};customElements.define("wardrobe-item-dialog",lt);var q="__retired__",Mt={search:"",location:"",type:"",colour:"",owner:""},dt=class extends g{constructor(){super(...arguments);this.filters={...Mt}}static{this.properties={...g.properties,filters:{state:!0}}}get dialog(){return this.renderRoot.querySelector("wardrobe-item-dialog")}filter(t,i){this.filters={...this.filters,[t]:i}}itemMatches(t){let{search:i,location:s,type:r,colour:o,owner:n}=this.filters;if((s===q?!t.retired:t.retired||s&&t.location_id!==s)||r&&t.type_id!==r||o&&t.main_colour!==o&&!t.accent_colours.includes(o)||n&&t.owner!==n)return!1;if(i){let d=[t.display_name,t.size,this.entryName("type",t.type_id),this.entryName("subtype",t.subtype_id),this.entryName("pattern",t.pattern_id),this.entryName("fit",t.fit_id),this.locationName(t.location_id),this.personName(t.owner)].filter(Boolean).join(" ").toLocaleLowerCase();return i.toLocaleLowerCase().split(/\s+/).every(p=>d.includes(p))}return!0}select(t,i,s){return l`<select
      aria-label=${i}
      @change=${r=>this.filter(t,r.target.value)}
    >
      <option value="" ?selected=${!this.filters[t]}>${i}</option>
      ${s.map(r=>l`<option value=${r.id} ?selected=${this.filters[t]===r.id}>${r.name}</option>`)}
    </select>`}renderCard(t){let s=[this.entryName("subtype",t.subtype_id)??this.entryName("type",t.type_id),t.size,this.personName(t.owner)].filter(Boolean).join(" \xB7 ");return l`<article class="card item ${t.retired?"retired":""}">
      <button class="open" @click=${()=>this.dialog.open(t)} aria-label="Edit ${t.display_name}">
        <wardrobe-photo .api=${this.api} .photoId=${t.photo} .colour=${t.main_colour}></wardrobe-photo>
        <div class="text">
          <span class="name">${t.display_name}</span>
          <span class="muted details">${s}</span>
          <span class="row swatches">
            ${[t.main_colour,...t.accent_colours].map(r=>l`<span class="swatch" title=${_(r)} style="background: ${T[r]}"></span>`)}
          </span>
        </div>
      </button>
      ${t.retired?l`<span class="muted where">Retired</span>`:l`<select
            class="where"
            aria-label="Move ${t.display_name}"
            @change=${r=>this.run(()=>this.api.moveItem(t.id,r.target.value))}
          >
            ${this.sortedLocations.map(r=>l`<option value=${r.id} ?selected=${r.id===t.location_id}>${r.name}</option>`)}
          </select>`}
    </article>`}render(){let t=this.catalogue.lists,i=this.catalogue.items.filter(n=>this.itemMatches(n)).sort((n,d)=>n.display_name.localeCompare(d.display_name)),s=Object.values(this.filters).some(Boolean),r=this.catalogue.locations.length===0,o=this.catalogue.items.filter(n=>n.retired).length;return l`
      <div class="toolbar row">
        <input
          class="search"
          type="search"
          placeholder="Search"
          .value=${this.filters.search}
          @input=${n=>this.filter("search",n.target.value)}
        />
        ${this.select("location","All locations",[...this.sortedLocations,...o||this.filters.location===q?[{id:q,name:`Retired (${o})`}]:[]])}
        ${this.select("type","All types",b(t.type))}
        ${this.select("colour","All colours",this.catalogue.colours.map(n=>({id:n,name:_(n)})))}
        ${this.people.length?this.select("owner","Everyone's",this.people):c}
        ${s?l`<button @click=${()=>this.filters={...Mt}}>Clear</button>`:c}
        <span class="spacer"></span>
        <button
          class="primary"
          ?disabled=${r}
          title=${r?"Add a location first":""}
          @click=${()=>this.dialog.open(null,this.filters.location===q?"":this.filters.location)}
        >
          Add item
        </button>
      </div>
      ${i.length?l`<div class="grid">${i.map(n=>this.renderCard(n))}</div>`:l`<p class="muted empty">
            ${r?"Start by adding a location, such as a wardrobe or a drawer, on the Locations tab.":s?"Nothing matches these filters.":o===this.catalogue.items.length&&o?'Every item is retired. Choose "Retired" under All locations to see them.':"No clothes yet. Add your first item."}
          </p>`}
      <wardrobe-item-dialog .hass=${this.hass} .api=${this.api} .catalogue=${this.catalogue}></wardrobe-item-dialog>
    `}static{this.styles=[v,m`
      :host {
        display: block;
      }
      .toolbar {
        margin-bottom: 16px;
      }
      .search {
        flex: 1 1 200px;
        min-width: 160px;
      }
      .spacer {
        flex: 1;
      }
      .grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
        gap: 12px;
      }
      .item {
        display: flex;
        flex-direction: column;
        overflow: hidden;
      }
      .item.retired {
        opacity: 0.6;
      }
      button.open {
        display: flex;
        flex-direction: column;
        flex: 1;
        padding: 0;
        border: none;
        border-radius: 0;
        text-align: left;
      }
      button.open:hover {
        background: var(--secondary-background-color);
      }
      wardrobe-photo {
        width: 100%;
        aspect-ratio: 1;
      }
      .text {
        display: flex;
        flex-direction: column;
        gap: 4px;
        padding: 10px 12px 6px;
      }
      .name {
        font-weight: 500;
      }
      .details {
        font-size: 0.85rem;
      }
      .swatches {
        gap: 4px;
      }
      .where {
        margin: 0 12px 12px;
      }
      span.where {
        font-size: 0.85rem;
      }
      .empty {
        padding: 48px 16px;
        text-align: center;
      }
    `]}};customElements.define("wardrobe-items-view",dt);var Zt={type:"type_id",subtype:"subtype_id",pattern:"pattern_id",fit:"fit_id"},ct={type:"type",subtype:"subtype",pattern:"pattern",fit:"fit"},pt=class extends g{constructor(){super(...arguments);this.editing=null;this.mergeTargets={}}static{this.properties={...g.properties,editing:{state:!0},mergeTargets:{state:!0}}}uses(t,i){let s=Zt[t];return this.catalogue.items.filter(r=>r[s]===i).length}async saveEditing(t){t.preventDefault();let i=this.editing;if(!i?.name.trim())return;(i.id?await this.run(()=>this.api.renameListEntry(i.kind,i.id,i.name)):await this.run(()=>this.api.addListEntry(i.kind,i.name,i.parentId??null)))&&(this.editing=null)}async merge(t,i){let s=this.mergeTargets[`${t}:${i.id}`],r=this.catalogue.lists[t].find(n=>n.id===s);if(!r)return;let o=t==="type"?" Its subtypes move across too.":"";confirm(`Merge ${i.name} into ${r.name}? Every item that is ${i.name} becomes ${r.name}.${o}`)&&await this.run(()=>this.api.mergeListEntry(t,i.id,r.id))}async deleteEntry(t,i){let s=t==="type"?" Its subtypes are deleted with it.":"";confirm(`Delete the ${ct[t]} ${i.name}?${s}`)&&await this.run(()=>this.api.deleteListEntry(t,i.id))}nameForm(t){let i=this.editing;return l`<form class="row name-form" @submit=${this.saveEditing}>
      <input
        required
        placeholder=${t}
        .value=${i.name}
        @input=${s=>this.editing={...i,name:s.target.value}}
        @keydown=${s=>s.key==="Escape"&&(this.editing=null)}
      />
      <button type="button" @click=${()=>this.editing=null}>Cancel</button>
      <button type="submit" class="primary" ?disabled=${!i.name.trim()}>Save</button>
    </form>`}renderEntry(t,i,s){if(this.editing?.kind===t&&this.editing.id===i.id)return l`<li>${this.nameForm(i.name)}</li>`;let r=this.uses(t,i.id),o=`${t}:${i.id}`,n=this.mergeTargets[o]??"",d=s.filter(p=>p.id!==i.id);return l`<li class="entry">
      <span class="name">${i.name}</span>
      <span class="muted uses">${r===1?"1 item":`${r} items`}</span>
      <span class="row actions">
        <button @click=${()=>this.editing={kind:t,id:i.id,name:i.name}}>Rename</button>
        ${d.length?l`<select
                aria-label="Merge ${i.name} into"
                @change=${p=>this.mergeTargets={...this.mergeTargets,[o]:p.target.value}}
              >
                <option value="" ?selected=${!n}>Merge into…</option>
                ${d.map(p=>l`<option value=${p.id} ?selected=${p.id===n}>${p.name}</option>`)}
              </select>
              <button ?disabled=${!n} @click=${()=>this.merge(t,i)}>Merge</button>`:c}
        <button
          class="danger"
          ?disabled=${r>0}
          title=${r?"Items use it: merge it into another entry instead":""}
          @click=${()=>this.deleteEntry(t,i)}
        >
          Delete
        </button>
      </span>
    </li>`}addButton(t,i,s){return this.editing&&!this.editing.id&&this.editing.kind===t&&(this.editing.parentId??null)===i?this.nameForm(`New ${ct[t]}`):l`<button class="add" @click=${()=>this.editing={kind:t,parentId:i,name:""}}>${s}</button>`}renderTypes(){let t=b(this.catalogue.lists.type),i=b(this.catalogue.lists.subtype),s=new Map(t.map(o=>[o.id,o.name])),r=b(i.map(o=>({...o,name:`${s.get(o.parent_id??"")} \u203A ${o.name}`})));return l`<section class="card">
      <h3>Types and subtypes</h3>
      <ul>
        ${t.map(o=>l`${this.renderEntry("type",o,t)}
            <li class="nested">
              <ul>
                ${i.filter(n=>n.parent_id===o.id).map(n=>this.renderEntry("subtype",n,r))}
                <li>${this.addButton("subtype",o.id,`Add a subtype of ${o.name}`)}</li>
              </ul>
            </li>`)}
      </ul>
      ${this.addButton("type",null,"Add type")}
    </section>`}renderFlat(t,i){let s=b(this.catalogue.lists[t]);return l`<section class="card">
      <h3>${i}</h3>
      <ul>
        ${s.map(r=>this.renderEntry(t,r,s))}
      </ul>
      ${this.addButton(t,null,`Add ${ct[t]}`)}
    </section>`}render(){return l`<div class="columns">
      ${this.renderTypes()}
      <div class="stack">${this.renderFlat("pattern","Patterns")} ${this.renderFlat("fit","Fits")}</div>
    </div>`}static{this.styles=[v,m`
      :host {
        display: block;
      }
      .columns {
        display: grid;
        grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
        gap: 16px;
        align-items: start;
      }
      .stack {
        display: flex;
        flex-direction: column;
        gap: 16px;
      }
      section {
        padding: 8px 16px 16px;
      }
      h3 {
        margin: 8px 0;
        font-weight: 500;
      }
      ul {
        margin: 0 0 8px;
        padding: 0;
        list-style: none;
      }
      .nested > ul {
        margin: 0 0 8px 24px;
        border-left: 2px solid var(--divider-color);
        padding-left: 12px;
      }
      .entry {
        display: grid;
        grid-template-columns: 1fr auto;
        gap: 4px 12px;
        align-items: center;
        padding: 8px 0;
        border-bottom: 1px solid var(--divider-color);
      }
      .nested .entry {
        border-bottom: none;
        padding: 4px 0;
      }
      .name {
        font-weight: 500;
      }
      .uses {
        font-size: 0.85rem;
      }
      .actions {
        grid-column: 1 / -1;
        gap: 6px;
      }
      .actions button,
      .actions select {
        min-height: 30px;
        font-size: 0.85rem;
      }
      button.add {
        border-style: dashed;
        margin: 6px 0;
      }
      .name-form {
        margin: 6px 0;
      }
      .name-form input {
        flex: 1;
        min-width: 140px;
      }
      @media (max-width: 900px) {
        .columns {
          grid-template-columns: 1fr;
        }
      }
    `]}};customElements.define("wardrobe-lists-view",pt);var ht=class extends g{constructor(){super(...arguments);this.adding=!1;this.editing=null;this.draft={name:"",kind:"wardrobe",area_id:null};this.moveTargets={}}static{this.properties={...g.properties,adding:{state:!0},editing:{state:!0},draft:{state:!0},moveTargets:{state:!0}}}get areas(){return Object.values(this.hass.areas??{}).map(t=>({id:t.area_id,name:t.name})).sort((t,i)=>t.name.localeCompare(i.name))}startAdding(){this.editing=null,this.adding=!0,this.draft={name:"",kind:"wardrobe",area_id:null}}startEditing(t){this.adding=!1,this.editing=t.id,this.draft={name:t.name,kind:t.kind,area_id:t.area_id}}cancel(){this.adding=!1,this.editing=null}async save(t){t.preventDefault();let{name:i,kind:s,area_id:r}=this.draft;(this.editing?await this.run(()=>this.api.updateLocation(this.editing,{name:i,kind:s,area_id:r})):await this.run(()=>this.api.addLocation(i,s,r)))&&this.cancel()}async deleteLocation(t){confirm(`Delete ${t.name}?`)&&await this.run(()=>this.api.deleteLocation(t.id))}async moveAll(t){let i=this.locationName(this.moveTargets[t.id]??null);i&&await this.run(()=>this.api.moveAll(t.name,i))}renderForm(){let t=this.draft;return l`<form class="card editor" @submit=${this.save}>
      <label class="field">
        Name
        <input
          required
          .value=${t.name}
          @input=${i=>this.draft={...t,name:i.target.value}}
        />
      </label>
      <label class="field">
        Kind
        <select @change=${i=>this.draft={...t,kind:i.target.value}}>
          ${this.catalogue.location_kinds.map(i=>l`<option value=${i} ?selected=${i===t.kind}>${_(i)}</option>`)}
        </select>
      </label>
      <label class="field">
        Area
        <select
          @change=${i=>this.draft={...t,area_id:i.target.value||null}}
        >
          <option value="" ?selected=${!t.area_id}>No area</option>
          ${this.areas.map(i=>l`<option value=${i.id} ?selected=${i.id===t.area_id}>${i.name}</option>`)}
        </select>
      </label>
      <div class="row buttons">
        <button type="button" @click=${this.cancel}>Cancel</button>
        <button type="submit" class="primary" ?disabled=${!t.name.trim()}>${this.editing?"Save":"Add"}</button>
      </div>
    </form>`}renderLocation(t){if(this.editing===t.id)return this.renderForm();let i=this.sortedLocations.filter(o=>o.id!==t.id),s=t.area_id?this.hass.areas?.[t.area_id]?.name:void 0,r=this.moveTargets[t.id]??"";return l`<article class="card location">
      <div class="heading">
        <span class="name">${t.name}</span>
        <span class="muted">${[_(t.kind),s].filter(Boolean).join(" \xB7 ")}</span>
      </div>
      <span class="count">${t.item_count} ${t.item_count===1?"item":"items"}</span>
      <div class="row actions">
        ${t.item_count&&i.length?l`<select
                aria-label="Move everything in ${t.name} to"
                @change=${o=>this.moveTargets={...this.moveTargets,[t.id]:o.target.value}}
              >
                <option value="" ?selected=${!r}>Move everything to…</option>
                ${i.map(o=>l`<option value=${o.id} ?selected=${o.id===r}>${o.name}</option>`)}
              </select>
              <button ?disabled=${!r} @click=${()=>this.moveAll(t)}>Move</button>`:c}
        <span class="spacer"></span>
        <button @click=${()=>this.startEditing(t)}>Edit</button>
        <button
          class="danger"
          ?disabled=${t.item_count>0}
          title=${t.item_count?"Move its items elsewhere first":""}
          @click=${()=>this.deleteLocation(t)}
        >
          Delete
        </button>
      </div>
    </article>`}render(){return l`
      <div class="row toolbar">
        <span class="muted">Wardrobes, drawers, shelves, the laundry — anywhere clothes can be.</span>
        <span class="spacer"></span>
        <button class="primary" @click=${this.startAdding} ?disabled=${this.adding}>Add location</button>
      </div>
      ${this.adding?this.renderForm():c}
      <div class="list">${this.sortedLocations.map(t=>this.renderLocation(t))}</div>
      ${this.catalogue.locations.length||this.adding?c:l`<p class="muted empty">No locations yet.</p>`}
    `}static{this.styles=[v,m`
      :host {
        display: block;
        max-width: 900px;
      }
      .toolbar {
        margin-bottom: 16px;
      }
      .spacer {
        flex: 1;
      }
      .list {
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .location {
        display: grid;
        grid-template-columns: 1fr auto;
        gap: 8px 16px;
        padding: 14px 16px;
      }
      .heading {
        display: flex;
        flex-direction: column;
        gap: 2px;
      }
      .name {
        font-size: 1.05rem;
        font-weight: 500;
      }
      .count {
        align-self: center;
        color: var(--secondary-text-color);
      }
      .actions {
        grid-column: 1 / -1;
      }
      .editor {
        display: grid;
        grid-template-columns: 2fr 1fr 1fr;
        gap: 12px;
        padding: 16px;
        margin-bottom: 10px;
      }
      .editor .buttons {
        grid-column: 1 / -1;
        justify-content: flex-end;
      }
      .empty {
        padding: 32px 0;
        text-align: center;
      }
      @media (max-width: 640px) {
        .editor {
          grid-template-columns: 1fr;
        }
      }
    `]}};customElements.define("wardrobe-locations-view",ht);var Yt=[{id:"items",label:"Items"},{id:"locations",label:"Locations"},{id:"lists",label:"Lists"}],Xt=6e3,ut=class extends f{constructor(){super(...arguments);this.narrow=!1;this.tab="items";this.api=new j(()=>this.hass);this.showToast=t=>{this.toast=t.detail,window.clearTimeout(this.toastTimer),this.toastTimer=window.setTimeout(()=>this.toast=void 0,Xt)}}static{this.properties={hass:{attribute:!1},narrow:{type:Boolean},catalogue:{state:!0},tab:{state:!0},failure:{state:!0},toast:{state:!0}}}connectedCallback(){super.connectedCallback(),this.addEventListener(W,this.showToast),this.hass&&this.subscribe()}disconnectedCallback(){super.disconnectedCallback(),this.removeEventListener(W,this.showToast),this.unsubscribe?.then(t=>t()).catch(()=>{}),this.unsubscribe=void 0}willUpdate(t){t.has("hass")&&this.hass&&!this.unsubscribe&&this.isConnected&&(this.hass.loadBackendTranslation("exceptions","wardrobe"),this.subscribe())}subscribe(){this.unsubscribe||(this.failure=void 0,this.unsubscribe=this.api.subscribe(t=>this.catalogue=t),this.unsubscribe.catch(t=>{this.unsubscribe=void 0,this.failure=K(this.hass,t)}))}renderView(){if(this.failure)return l`<div class="message">
        <p class="error">${this.failure}</p>
        <button @click=${()=>this.subscribe()}>Try again</button>
      </div>`;if(!this.catalogue||!this.hass)return l`<p class="message muted">Loading…</p>`;let t={hass:this.hass,api:this.api,catalogue:this.catalogue,narrow:this.narrow};switch(this.tab){case"locations":return l`<wardrobe-locations-view .hass=${t.hass} .api=${t.api} .catalogue=${t.catalogue}
          ?narrow=${t.narrow}></wardrobe-locations-view>`;case"lists":return l`<wardrobe-lists-view .hass=${t.hass} .api=${t.api} .catalogue=${t.catalogue}
          ?narrow=${t.narrow}></wardrobe-lists-view>`;default:return l`<wardrobe-items-view .hass=${t.hass} .api=${t.api} .catalogue=${t.catalogue}
          ?narrow=${t.narrow}></wardrobe-items-view>`}}render(){return l`
      <header>
        <div class="toolbar">
          <ha-menu-button .hass=${this.hass} .narrow=${this.narrow}></ha-menu-button>
          <h1>Wardrobe</h1>
        </div>
        <nav role="tablist">
          ${Yt.map(t=>l`<button
              role="tab"
              aria-selected=${t.id===this.tab}
              class=${t.id===this.tab?"active":""}
              @click=${()=>this.tab=t.id}
            >
              ${t.label}
            </button>`)}
        </nav>
      </header>
      <main>${this.renderView()}</main>
      ${this.toast?l`<div class="toast" role="alert">
            <span>${this.toast}</span>
            <button @click=${()=>this.toast=void 0} aria-label="Dismiss">✕</button>
          </div>`:c}
    `}static{this.styles=[v,m`
      :host {
        display: block;
        min-height: 100vh;
        background: var(--primary-background-color);
      }
      header {
        position: sticky;
        top: 0;
        z-index: 2;
        background: var(--app-header-background-color, var(--primary-color));
        color: var(--app-header-text-color, var(--text-primary-color, #fff));
        border-bottom: var(--app-header-border-bottom, none);
      }
      .toolbar {
        display: flex;
        align-items: center;
        height: 56px;
        padding: 0 12px;
        gap: 8px;
      }
      h1 {
        margin: 0;
        font-size: 1.25rem;
        font-weight: 400;
      }
      nav {
        display: flex;
        padding: 0 8px;
      }
      nav button {
        min-height: 44px;
        border: none;
        border-radius: 0;
        border-bottom: 2px solid transparent;
        color: inherit;
        opacity: 0.75;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-size: 0.85rem;
      }
      nav button:hover:not(:disabled) {
        background: rgba(255, 255, 255, 0.08);
      }
      nav button.active {
        opacity: 1;
        border-bottom-color: currentColor;
      }
      main {
        padding: 16px;
        max-width: 1400px;
        margin: 0 auto;
      }
      .message {
        padding: 48px 16px;
        text-align: center;
      }
      .toast {
        position: fixed;
        left: 50%;
        bottom: 24px;
        z-index: 10;
        transform: translateX(-50%);
        display: flex;
        align-items: center;
        gap: 12px;
        max-width: calc(100vw - 32px);
        padding: 10px 10px 10px 16px;
        border-radius: 8px;
        background: var(--secondary-text-color, #333);
        color: var(--primary-background-color, #fff);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
      }
      .toast button {
        min-height: 28px;
        padding: 0 8px;
        border: none;
        color: inherit;
      }
    `]}};customElements.define("wardrobe-panel",ut);
/*! Bundled license information:

@lit/reactive-element/css-tag.js:
  (**
   * @license
   * Copyright 2019 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   *)

@lit/reactive-element/reactive-element.js:
lit-html/lit-html.js:
lit-element/lit-element.js:
  (**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   *)

lit-html/is-server.js:
  (**
   * @license
   * Copyright 2022 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   *)
*/
