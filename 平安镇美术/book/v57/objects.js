// All objects are drawn on a 64-unit grid. The embroidery stays inside the silhouette.
const ink = {
  lamp:'<path fill="#d7a058" d="M30 0h4v60h-4z"/><path fill="#982f21" d="M26 63l2-17h8l2 17-6-2z"/><path fill="url(#red)" d="M18 10Q-8 28 18 46H46Q72 28 46 10Z"/><path stroke="#ffd381" fill="none" d="M24 10Q8 26 24 46M40 10Q56 26 40 46M32 10V46"/><path fill="url(#gold)" d="M16 6H48V12H16ZM16 44H48V50H16Z"/><circle fill="#ffe4a1" cx="32" cy="28" r="9"/><path d="M32 22l6 6-6 6-6-6z" fill="#ba4626"/>',
  album:'<g transform="rotate(-10 32 32)"><path d="M12 8H54V58H12Z" fill="#523422"/><path d="M10 6H52V55Q10 54 10 56Z" fill="url(#jade)"/><path fill="#ffe7b2" d="M34 10h12v33H34ZM12 53h39v3H12Z"/><path stroke="#ffcb77" d="M16 7V54M10 13h10m-10 9h10m-10 9h10m-10 9h10m-10 9h10"/><path stroke="#8b452e" d="M40 13v20"/><path fill="#cf4729" d="M38 35h5v5h-5zM24 54h7v9l-3-3-4 3z"/></g>',
  letter:'<g transform="rotate(-7 32 32)"><path fill="#742e20" d="M4 15H61V54H4Z"/><path fill="url(#red)" stroke="#ffcb82" d="M2 12H60V52H2Z"/><path fill="none" stroke="#ffd692" d="M3 51l24-19m10 0 22 19M3 14l28 22 28-22"/><path fill="url(#gold)" d="M31 22l10 10-10 10-10-10z"/><path fill="#a13524" d="M31 28l4 4-4 4-4-4z"/></g>',
  bell:'<path d="M32 24V58M27 57H37" stroke="#a14230" stroke-width="4"/><path d="M32 16C-2 26 46 37 24 13S60 19 32 16" fill="none" stroke="#bc4028" stroke-width="4"/><path fill="url(#gold)" stroke="#9a5926" d="M11 45Q17 43 17 31C18 13 46 13 47 31Q47 43 53 45Q33 54 11 45Z"/><path stroke="#a3592a" fill="none" d="M17 41Q32 45 47 41"/><circle cx="32" cy="33" r="5" fill="#fff3b4"/><circle cx="32" cy="52" r="5" fill="#d38536"/>',
  plum:'<path d="M32 4V60" stroke="#995137" stroke-width="3"/><path d="M32 41L21 62l10-4 4 4 2-19" fill="url(#red)"/><path d="M32 53L7 26 32 2l25 24z" fill="url(#jade)" stroke="#ffdd8f" stroke-width="2"/>'+[0,72,144,216,288].map(a=>'<ellipse transform="rotate('+a+' 32 27)" rx="5.7" ry="9" cx="32" cy="18" fill="url(#gold)"/>').join('')+'<circle cx="32" cy="27" r="4" fill="#c64727"/>',
  scroll:'<g transform="rotate(12 32 32)"><path d="M13 10H51V53H13Z" fill="#ffebbd" stroke="#9c5c2d"/><path d="M16 41L29 24 35 32 42 26 49 44Z" fill="url(#jade)"/><circle cx="41" cy="20" r="5" fill="#c94b26"/><path d="M7 9H57M7 54H57" stroke="#73442b" stroke-width="5"/><path d="M12 9H52M12 54H52" stroke="url(#gold)" stroke-width="8"/></g>',
  back:'<path d="M39 14L19 32l20 18M20 32h32"/>',close:'<path d="M16 16L48 48M48 16L16 48"/>',ok:'<path d="M11 31l14 14 28-29"/>',next:'<path d="M24 14L43 32 24 50"/>'
}
function symbol(key){
  const art = '<svg class="ico '+key+'" aria-hidden="true" viewBox="0 0 64 64">'+ink[key]+'</svg>'
  return art
}
function paints(){
  return '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'+Object.entries({red:['#ff9360','#d44828','#90251d'],gold:['#fff4b5','#ffc66b','#c67e2a'],jade:['#64a996','#28736b','#164441']}).map(([key,stops])=>'<linearGradient id="'+key+'" x2=".35" y2="1">'+stops.map((s,i)=>'<stop offset="'+i/2+'" stop-color="'+s+'"/>').join('')+'</linearGradient>').join('')+'</defs></svg>'
}
function plaque(style){
  const border = {
    A:'M21 5 H219 Q219 16 233 17 L233 48 Q219 48 219 60 H21 Q21 48 7 48 V17 Q21 16 21 5Z',
    B:'M6 8 H234 V56 H6Z',
    C:'M8 33Q8 9 30 8L209 5Q233 6 232 30Q233 53 213 55L33 59Q7 58 8 33Z'
  }[style]
  const flower = style==='A'?'<path d="M11 33l8-7 7 7-7 7z M229 33l-8-7-7 7 7 7z" fill="#ffd98c"/>':style==='B'?'<path stroke="#ede2ae" stroke-width="2" d="M2 5v54M238 5v54M17 27v10M223 27v10"/>':'<path d="M18 28l10 10m0-10L18 38M212 25l10 10m0-10l-10 10" stroke="#ffd398" stroke-width="2"/>'
  return '<svg aria-hidden="true" class="plaque" viewBox="0 0 240 68" preserveAspectRatio="none"><path transform="translate(0 4)" fill="'+(style==='B'?'#163e37':'#742d22')+'" d="'+border+'"/><path fill="url(#'+(style==='B'?'jade':'red')+')" stroke="#edb162" stroke-width="2" d="'+border+'"/><path fill="none" stroke="#ffe0a1" stroke-width="1" stroke-dasharray="'+(style==='C'?'4 3':'none')+'" transform="translate(6 5) scale(.95 .84)" d="'+border+'"/>'+flower+'</svg>'
}
// Three ways of opening the same New Year letter
function invitationArt(style,title){
  const shell={
    A:'<path d="M5 26L140 4 275 26V93H5Z" fill="url(#red)" stroke="#ffce81" stroke-width="2"/><path d="M10 30L140 10 270 30V88H10Z M5 26L140 46 275 26M10 87l68-36M270 87l-68-36" fill="none" stroke="#ffd582"/><path fill="#ffcf78" d="M15 36h11v3h-8v8h-3ZM265 36h-11v3h8v8h3Z"/>',
    B:'<path d="M15 18H265V86H15Z" fill="url(#jade)" stroke="#bf813c"/><path d="M16 23H264V81H16Z M80 23V81M200 23V81" fill="none" stroke="#d9bd73"/><path d="M17 8v88M263 8v88" stroke="#5d3526" stroke-width="13"/><path stroke="url(#gold)" d="M17 15v73M263 15v73" stroke-width="15"/><path stroke="#d6c380" fill="none" d="M27 34Q41 16 55 34T79 34M201 70q13-19 26 0t25 0M27 39Q41 21 55 39T79 39M201 75q13-19 26 0t25 0"/>',
    C:'<path d="M15 28L78 9 126 16 260 8 270 82 23 93Z" fill="#76a896" stroke="#68422b"/><path d="M7 20L268 16 272 85 9 89Z" fill="#fff2ce" stroke="#ad5a35" stroke-width="2"/><path d="M15 26L262 22 264 79 16 83Z" stroke="#cb774f" stroke-dasharray="5 3" fill="none"/><path d="M9 20q78 47 116 22L267 17" stroke="#b67751" fill="none"/><path d="M237 32l15-1 2 21h-15Z" fill="#de6948"/><circle cx="245" cy="41" r="5" fill="#ffecbc"/>'
  }[style]
  const seal='<g transform="translate('+(style==='C'?'53 51':style==='A'?'140 32':'140 24')+')"><circle r="17" fill="#9c3222" stroke="#f7d995" stroke-width="1.5"/>'+[0,72,144,216,288].map(a=>'<ellipse transform="rotate('+a+')" cy="-7" rx="3.7" ry="6" fill="url(#gold)"/>').join('')+'<circle r="2" fill="#ffe0a1"/></g>'
  return '<svg viewBox="0 0 280 101" aria-hidden="true">'+shell+seal+'</svg><span>'+title+'</span>'
}
