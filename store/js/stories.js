// Her pijamanın uyku masalı. Ürün sayfasında, SESA Asistan'da ve paketteki karekodlu kartta
// (masal/<spin>/ sayfası) kullanılır. Her masal "uyku vakti" ile biter: pijama giymek bir ritüele dönüşür.
// line: vitrinde ürün ekrana gelince görünen iki satırlık masal cümlesi
// hero: masalın kahramanı · title: masal adı · text: paragraflar · ask: uyumadan önce çocuğa sorulacak soru
export const STORIES = {
  '3020': {
    line: ['Noel Baba yolda,', 'kurabiyeler fırında.'],
    hero: 'Can', emoji: '🎅', title: 'Can ve Kayıp Kurabiye',
    text: [
      'Yılbaşı gecesi Can, Noel Baba için bir tabak zencefilli kurabiye hazırladı. Ama sabah bir baktı ki kurabiyelerden biri eksik! Ayak izleri çam ağacının altına, hediye paketlerinin arasına gidiyordu.',
      'Can izleri takip etti ve paketlerin arkasında küçük bir kurabiye adam buldu: “Ben de Noel Baba’yı görmek istedim” dedi. Can gülümsedi, onu pencerenin önüne oturttu. İkisi birlikte karların yağışını izlediler. Sonra Can yatağına girdi; çünkü Noel Baba yalnızca uyuyan çocukların evine uğrardı.',
    ],
    ask: 'Noel Baba’dan bu yıl ne dilerdin?',
  },
  '4013': {
    line: ['Kar taneleri dans eder,', 'Elif’in kurdelesi parlar.'],
    hero: 'Elif', emoji: '🎄', title: 'Elif’in Çam Ağacı',
    text: [
      'Elif, yılbaşı ağacının en tepesine yıldızı takmak için parmak uçlarında yükseldi. Tam o anda ağaçtaki küçük zencefilli kurabiye göz kırptı: “Bu gece süsler canlanacak, sakın uyumayı unutma” dedi.',
      'Elif yorganına sarıldı ve gözlerini kapadı. Rüyasında süsler ağacın dallarında dans etti, hediye paketleri birbirine fiyonk takarak selam verdi, Noel Baba da pencereden el salladı. Sabah olunca ağacın altında, kırmızı kurdeleli küçük bir kutu onu bekliyordu.',
    ],
    ask: 'Ağacına hangi süsü takmak istersin?',
  },
  '3010': {
    line: ['Oyun bitti mi?', 'Rüyada yeni bölüm başlıyor.'],
    hero: 'Ege', emoji: '🎮', title: 'Ege ve Son Bölüm',
    text: [
      'Ege’nin en sevdiği oyunda bir bölüm vardı ki bir türlü geçilmiyordu. Her denemede ekranda “TRY AGAIN” yazıyordu. Ege oyun kolunu bırakmadı; bir daha, bir daha denedi.',
      'Akşam olunca annesi “Uyku vakti” dedi. Ege biraz üzüldü ama yatağına girdi. Rüyasında oyunun içine girdi; yeşil, mavi, sarı oyun kolları ona yol gösterdi ve son kapının önüne geldi. Kapıda kocaman harflerle “START” yazıyordu. Ege öğrendi ki dinlenmiş bir kahraman her bölümü geçer.',
    ],
    ask: 'Kendi oyununu yapsan kahramanın kim olurdu?',
  },
  '4014': {
    line: ['Ormanın en minik dostu,', 'Ceylan’la uykuya.'],
    hero: 'Lina', emoji: '🦌', title: 'Lina ve Yavru Ceylan',
    text: [
      'Lina, bahçenin sonundaki ormanda yolunu kaybetmiş bir yavru ceylan buldu. Ceylan titriyordu; Lina onu kollarına aldı, saçındaki çiçeklerden birini kulağının arkasına taktı.',
      'Birlikte bulutların gölgesinde, mantarların ve çiçeklerin arasından yürüdüler. Sonunda ceylanın annesini bir ağacın altında buldular. Anne ceylan teşekkür etmek için başını eğdi. Lina eve döndüğünde hava kararmıştı; yatağına uzandı ve yavru ceylanın da şimdi annesinin yanında uyuduğunu düşünerek gözlerini kapadı.',
    ],
    ask: 'Ormanda hangi hayvanla arkadaş olmak isterdin?',
  },
  '3025': {
    line: ['Son düdük çaldı,', 'kaptan dinlenmeye.'],
    hero: 'Arda', emoji: '⚽', title: 'Arda’nın Altın Golü',
    text: [
      'Mahallenin final maçı bugündü. Arda topu ayağına aldı, iki rakibi geçti ve kaleye doğru vurdu: “GOL!” Bütün takım sevinçle onun etrafına toplandı, kupa Arda’nın elindeydi.',
      'Eve dönünce Arda kupayı yatağının yanına koydu. Babası “İyi futbolcular iyi uyur” dedi. Arda gözlerini kapadı; rüyasında stadyum ışıkları yavaş yavaş söndü, tribünler sessizleşti, top da kalenin ağlarında usulca uykuya daldı. Yarın yeni bir antrenman vardı.',
    ],
    ask: 'Bir gol atsan sevincini nasıl kutlardın?',
  },
  '4002': {
    line: ['Kırmızı, turuncu, mor:', 'rüyada çilek bahçesi.'],
    hero: 'Ada', emoji: '🍓', title: 'Ada’nın Renkli Çilekleri',
    text: [
      'Ada’nın büyükannesinin bahçesinde çok tuhaf çilekler yetişirdi: kırmızılar, turuncular ve hatta morlar! Her renk başka bir tat saklardı; kırmızı tatlı, turuncu güneşli, mor ise gizemli.',
      'Ada akşamları her renkten birer çilek toplar, sepetine koyardı. Büyükannesi “Mor çileği yastığının altına koy, sana güzel bir rüya getirir” derdi. Ada öyle yaptı; o gece rüyasında çilek tarlasında koştu, kelebeklerle oynadı ve sabaha kadar tatlı tatlı uyudu.',
    ],
    ask: 'Bir çilek olsan hangi renk olmak isterdin?',
  },
  '3024': {
    line: ['Dinozorlar esnedi,', 'orman uykuya daldı.'],
    hero: 'Deniz', emoji: '🦕', title: 'Uzun Boyunlu Dostum',
    text: [
      'Deniz’in rüyalarında hep aynı dost vardı: palmiyelerden bile uzun boyunlu, turuncu bir dinozor. Adı Boncuk’tu. Deniz onun sırtına biner, yanardağların ve kocaman yaprakların arasında gezerdi.',
      'Bir gün Boncuk esnedi: “Dinozorlar da uyur, biliyor musun?” Güneş batarken bütün dinozorlar palmiyelerin altına kıvrıldı. Deniz de Boncuk’un yanına uzandı, yıldızları saydı ve on ikiye gelmeden uyuyakaldı.',
    ],
    ask: 'Bir dinozorun olsa adını ne koyardın?',
  },
  '4010': {
    line: ['Mırr mırr…', 'kedicikler uykuda.'],
    hero: 'Zeynep', emoji: '🐱', title: 'Uykucu Kedicikler',
    text: [
      'Zeynep’in evinde üç yavru kedi vardı: turuncu Tarçın, pembe Pamuk ve gri Duman. Gün boyu kelebek kovalar, yün yumağıyla oynar, Zeynep’in peşinden ayrılmazlardı.',
      'Akşam olunca üçü de Zeynep’in yatağının ayak ucuna kıvrılırdı. Önce Tarçın esnerdi, sonra Pamuk, en son da Duman. Zeynep de onlarla birlikte esner, “mırr mırr” diye mırıldanırdı. Odayı tatlı bir sessizlik kaplar, dördü birden rüyalara yelken açardı.',
    ],
    ask: 'Bir kedin olsa en çok hangi oyunu oynardınız?',
  },
  'D-1003': {
    line: ['Göz bandını tak,', 'yıldızlar seni beklesin.'],
    hero: 'Kerem', emoji: '🌙', title: 'Kerem’in Gece Bandı',
    text: [
      'Kerem’in kırmızı ekose pijamasıyla birlikte küçük bir göz bandı gelmişti. Üzerinde ay ve yıldızlar vardı. Annesi “Bu sihirli bir band, takınca rüyalar daha hızlı gelir” dedi.',
      'Kerem önce inanmadı. Ama bandı taktığı anda karanlıkta minik yıldızlar parlamaya başladı. Ay ona göz kırptı: “Hadi, bu gece bulutların üstünde dolaşacağız.” Kerem gülümsedi, yorganını çekti ve bulutların arasında uçarken mışıl mışıl uyudu.',
    ],
    ask: 'Rüyanda nereye uçmak isterdin?',
  },
  '4012': {
    line: ['Her madalyonda bir çiçek,', 'her çiçekte bir rüya.'],
    hero: 'Selin', emoji: '🌸', title: 'Selin’in Çiçek Madalyonu',
    text: [
      'Selin’in büyükannesi ona içinde minik çiçekler saklı bir madalyon hediye etti. “Her gece bir çiçek açar ve sana bir rüya getirir” dedi.',
      'O gece madalyondaki pembe çiçek açtı; Selin rüyasında papatyaların, lalelerin ve menekşelerin arasında yürüdü. Ertesi gece mavi çiçek açtı ve bir göl kenarına götürdü onu. Selin artık her akşam erkenden yatağa giriyor, bu gece hangi çiçeğin açacağını merak ediyordu.',
    ],
    ask: 'Bu gece hangi renk çiçeğin açmasını isterdin?',
  },
  '3022': {
    line: ['Top ağlarda,', 'yıldızlar tribünde.'],
    hero: 'Emir', emoji: '🥅', title: 'Emir’in Gece Maçı',
    text: [
      'Emir, kaleci eldivenlerini hiç çıkarmak istemezdi. Bütün gün bahçede topları tutar, kupalar kazandığını hayal ederdi.',
      'Bir gece rüyasında gökyüzünde kocaman bir saha belirdi. Yıldızlar tribünlere oturmuş, ay da hakemlik yapıyordu. Emir son penaltıyı kurtardı, yıldızlar alkışladı. Ay düdüğünü çaldı: “Maç bitti, uyku vakti!” Emir eldivenlerini yastığının yanına koydu ve gülümseyerek uyudu.',
    ],
    ask: 'Kaleci mi olmak isterdin, golcü mü?',
  },
  '3015': {
    line: ['Çamur, taş, tepe…', 'şimdi garaja dönüş.'],
    hero: 'Mert', emoji: '🚙', title: 'Mert ve Arazi Aracı',
    text: [
      'Mert’in hayali bir arazi aracıydı. Kocaman tekerlekleriyle çamurlu yollardan, taşlı tepelerden geçen, hiçbir yokuştan korkmayan bir araç.',
      'Bir gece rüyasında direksiyon onun elindeydi. Ormanı geçti, dereden atladı, tepenin en üstüne çıktı ve aşağıdaki ışıkları seyretti. Sonra yavaşça garaja döndü, motoru kapattı. “Yarın yeni bir macera” dedi ve aracının farlarıyla birlikte kendi gözlerini de kapattı.',
    ],
    ask: 'Aracınla ilk nereye giderdin?',
  },
  '3019': {
    line: ['Gece mavisi orman,', 'minik dinozor uykuda.'],
    hero: 'Efe', emoji: '🦖', title: 'Efe ve Gece Ormanı',
    text: [
      'Efe’nin pijamasındaki orman gece olunca canlanırdı. Turuncu dinozor ağaçların arasından çıkar, küçük yeşil dinozor da yanardağın arkasından el sallardı.',
      'Bir gece en küçük dinozor uyuyamadı. Efe ona bir ninni söyledi; palmiyeler hışırdadı, bulutlar yumuşacık bir yorgan gibi indi. Minik dinozor esnedi ve uyudu. Efe de ninninin son kelimesini söyleyemeden kendi yatağında uykuya daldı.',
    ],
    ask: 'Uyumayan bir dinozora hangi ninniyi söylerdin?',
  },
};

// Kısa masal sayfası adresi (karekod buraya gider): masal/<spin>/
export const storyPath = (p) => `masal/${p.spin || p.slug}/`;
