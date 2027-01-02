// Hitungan warna ringan tanpa pustaka 3D
export const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
export function hsl(h){let[r,g,b]=hex(h).map(v=>v/255);const M=Math.max(r,g,b),m=Math.min(r,g,b),l=(M+m)/2,d=M-m;if(!d)return[0,0,l];const s=d/(1-Math.abs(2*l-1)),k=M===r?((g-b)/d)%6:M===g?(b-r)/d+2:(r-g)/d+4;return[(k*60+360)%360,s,l]}
export const namaWarna=c=>{const[h,s,l]=hsl(c);if(l<.15)return'Hitam';if(s<.13||l>.9)return l>.85?'Putih':l<.2?'Hitam':'Abu';if(h>=195&&h<252)return l<.27?'Navy':'Biru';if(h>=252&&h<318)return'Ungu';if(h>=318||h<12)return l>.6||h>=318&&h<345?'Pink':'Merah';if(h<65){if(l>.62&&s<.62)return l>.86?'Putih':'Krem';if(l<.42&&s<.75)return'Cokelat';return h<38?(s<.42?'Cokelat':'Oranye'):s<.38&&l<.6?'Krem':'Kuning'}return h<165?'Hijau':'Tosca'};
