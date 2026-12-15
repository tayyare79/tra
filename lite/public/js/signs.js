// Display spelling only. Source names and the dispatch plan keep their OSM keys.
const spellings=new Map([
  ['Konyali mesut usta','Konyalı Mesut Usta'],['kokorecin alasi','Kokorecin Alası'],
  ['sec-tart','Seç-Tart'],['Sabirsiz','Sabırsız'],['Meyhane Batti','Meyhane Battı'],
  ["uluc reis'in yeri","Uluç Reis'in Yeri"],['Dombili Kokorec','Dombili Kokoreç'],
  ['Ayakustu Kahve','Ayaküstü Kahve'],['Oncu','Öncü'],['Ikram','İkram'],
  ['Doga Cafe','Doğa Cafe'],['karatas doner','Karataş Döner'],['yenidogan kokorec','Yenidoğan Kokoreç'],
  ['Yasam Vegan Kafe','Yaşam Vegan Kafe'],['Teyzem Borek','Teyzem Börek'],['Feristah','Feriştah'],
  ['Cellini masajkoltugu','Cellini Masaj Koltuğu'],['Kahve Askina','Kahve Aşkına'],
  ['Sakiz Adasi','Sakız Adası'],['Play Box cafe & Oyun Dunyasi','Play Box Cafe & Oyun Dünyası'],
  ['Birinci Kordon Balik restoran','Birinci Kordon Balık Restoran'],
  ['Birinci Kordon Balik Restoran','Birinci Kordon Balık Restoran'],
  ['ayak ustu lezzet duragi','Ayak Üstü Lezzet Durağı'],['kulub ali balik restaurant','Kulüp Ali Balık Restaurant'],
  ['dostlar firini','Dostlar Fırını'],['Ege Mektup Turku Evi','Ege Mektup Türkü Evi'],
  ['Kirik Gatal','Kırık Çatal'],['Kalabalik','Kalabalık'],['Kalabalik Meyhane','Kalabalık Meyhane'],
  ['Seyidoglu Market','Seyidoğlu Market'],['Yuzde/Yuz','Yüzde/Yüz'],['Erdogan Kebap','Erdoğan Kebap'],
  ["Marti'm","Martı'm"],['Gumus Balik','Gümüş Balık'],['Kule Balik','Kule Balık'],
  ['Sushi City Alsancak uzakdoğu restorani','Sushi City Alsancak Uzak Doğu Restoranı'],
  ['Kızler Ağası Hanı','Kızlarağası Hanı'],['GÖZLEMECÍM','Gözlemecim'],
  ['Yigitler Ekmek Firin','Yiğitler Ekmek Fırını'],['Meşhur Balikşçi İsa','Meşhur Balıkçı İsa'],
  ['Usta Tabaği','Usta Tabağı'],['Ustabași','Ustabaşı'],['Cumbalı Sokagi','Cumbalı Sokağı'],
  ['Cumhuriyet Square','Cumhuriyet Meydanı']
]);
export const shops=['Kitap','Çiçek','Kahve','Fırın','Giyim','Çay Evi','Kumru','Saat','Deri','Gözlük','Pastane','Plak'];
export const font='Arial, "Helvetica Neue", "DejaVu Sans", sans-serif';
export function displayName(raw){
  const name=raw.normalize('NFC');
  return clean(spellings.get(name)??name).replace(/ Bulvari$/u,' Bulvarı');
}
export const signText=raw=>displayName(raw).toLocaleUpperCase('tr-TR');
