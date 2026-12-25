const celebrities = {
  en: { name: "Ernest Hemingway", bio: "He wrote The Old Man and the Sea. Short sentences, big waves.", pillars: ["己亥", "辛未", "庚寅", "庚辰"], labels: ["Year", "Month", "Day", "Hour"] },
  fr: { name: "Claude Debussy", bio: "Le compositeur de Clair de lune. Trois notes et la pièce change d’ambiance.", pillars: ["壬戌", "戊申", "戊申", "甲寅"], labels: ["Année", "Mois", "Jour", "Heure"] },
  de: { name: "Albert Einstein", bio: "Der Physiker, der gezeigt hat, dass sogar die Zeit relativ ist.", pillars: ["己卯", "丁卯", "丙申", "甲午"], labels: ["Jahr", "Monat", "Tag", "Stunde"] },
  it: { name: "Luciano Pavarotti", bio: "Il tenore che ha fatto cantare Nessun dorma anche a chi non andava all’opera.", pillars: ["乙亥", "丙戌", "辛酉", "己丑"], labels: ["Anno", "Mese", "Giorno", "Ora"] },
  ko: { name: "차은우", bio: "아스트로 멤버이자 배우. 무대에서도 드라마에서도 만날 수 있어요.", pillars: ["丁丑", "癸卯", "辛未", "甲午"], labels: ["년주", "월주", "일주", "시주"] },
  ja: { name: "オノ・ヨーコ", bio: "音楽も現代アートも、遊び心いっぱいのアーティスト。", pillars: ["癸酉", "甲寅", "乙卯", "丙戌"], labels: ["年柱", "月柱", "日柱", "時柱"] },
  "zh-Hans": { name: "李小龙", bio: "把功夫打进全球银幕的人。", pillars: ["庚辰", "丁亥", "甲戌", "戊辰"], labels: ["年柱", "月柱", "日柱", "时柱"] },
  "zh-Hant": { name: "李小龍", bio: "把功夫打進全世界大銀幕的人。", pillars: ["庚辰", "丁亥", "甲戌", "戊辰"], labels: ["年柱", "月柱", "日柱", "時柱"] }
};

celebrities.vi = { ...celebrities.en, bio: "Tác giả Ông già và biển cả. Câu văn ngắn, sóng biển lớn.", labels: ["Năm", "Tháng", "Ngày", "Giờ"] };
celebrities.th = { ...celebrities.en, bio: "ผู้เขียนเฒ่าผจญทะเล ประโยคสั้น ๆ กับคลื่นลูกใหญ่", labels: ["ปี", "เดือน", "วัน", "ยาม"] };

const chartCharacters = {
  stems: { 甲:"jia", 乙:"yi", 丙:"bing", 丁:"ding", 戊:"wu", 己:"ji", 庚:"geng", 辛:"xin", 壬:"ren", 癸:"gui" },
  branches: { 子:"zi", 丑:"chou", 寅:"yin", 卯:"mao", 辰:"chen", 巳:"si", 午:"wu", 未:"wei", 申:"shen", 酉:"you", 戌:"xu", 亥:"hai" }
};

function showCelebrity(language) {
  const person = celebrities[language] || celebrities.en;
  const chart = document.getElementById("celebrity-chart");
  document.getElementById("celebrity-name").textContent = person.name;
  document.getElementById("celebrity-bio").textContent = person.bio;
  chart.replaceChildren(...person.pillars.map((pillar, index) => {
    const cell = document.createElement("div");
    cell.className = "celebrity-pillar";
    const label = document.createElement("span");
    label.textContent = person.labels[index];
    cell.append(label);

    const [stem, branch] = pillar;
    for (const [group, glyph, name] of [["stem", stem, chartCharacters.stems[stem]], ["branch", branch, chartCharacters.branches[branch]]]) {
      const card = document.createElement("img");
      card.src = "assets/charts/" + group + "-" + name + ".png";
      card.alt = glyph;
      card.lang = "zh";
      cell.append(card);
    }
    return cell;
  }));
  document.querySelector(".celebrity").hidden = false;
}
