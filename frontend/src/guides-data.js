const words = (fr, en, ar) => ({ fr, en, ar });

export const guides = {
  N01: {
    visual: 'groups',
    scenario: words('Au marché, tu ranges les pommes par caisses de 100, sachets de 10 et pommes seules.', 'At the market, sort apples into crates of 100, bags of 10 and single apples.', 'في السوق، رتّب التفاح في صناديق من 100، وأكياس من 10، وتفاحات منفردة.'),
    see: words('Dans 205, le 2 représente 2 centaines. Le 0 garde la place des dizaines. Le 5 représente 5 unités.', 'In 205, the 2 means 2 hundreds. The 0 keeps the tens place. The 5 means 5 ones.', 'في العدد 205، يدل الرقم 2 على مئتين. يحفظ 0 منزلة العشرات، ويدل 5 على 5 آحاد.'),
    example: [
      words('Pour écrire 342, commence par 3 centaines : 300.', 'To write 342, start with 3 hundreds: 300.', 'لكتابة 342، ابدأ بـ 3 مئات: 300.'),
      words('Ajoute 4 dizaines : 300 + 40.', 'Add 4 tens: 300 + 40.', 'أضف 4 عشرات: 300 + 40.'),
      words('Ajoute 2 unités : 300 + 40 + 2 = 342.', 'Add 2 ones: 300 + 40 + 2 = 342.', 'أضف وحدتين: 300 + 40 + 2 = 342.'),
      words('Pour comparer 342 et 324, les centaines sont égales. Compare les dizaines : 4 > 2, donc 342 > 324.', 'To compare 342 and 324, the hundreds are equal. Compare the tens: 4 > 2, so 342 > 324.', 'لمقارنة 342 و324، المئات متساوية. قارن العشرات: 4 > 2، إذن 342 > 324.'),
    ],
    task: words('Compose 213 avec les boutons. Ajoute d’abord 2 centaines, puis 1 dizaine et 3 unités.', 'Build 213 with the buttons. Add 2 hundreds, then 1 ten and 3 ones.', 'ركّب 213 باستعمال الأزرار. أضف أولا مئتين، ثم عشرة واحدة و3 آحاد.'),
    checked: words('Quel nombre est le plus grand ?', 'Which number is the greatest?', 'ما العدد الأكبر؟'),
    options: ['302', '320', '230'], correct: '320',
    explain: words('302 et 320 ont autant de centaines. 320 a 2 dizaines, contre 0 pour 302. 230 a moins de centaines.', '302 and 320 have the same hundreds. 320 has 2 tens and 302 has 0. 230 has fewer hundreds.', 'للعددين 302 و320 المئات نفسها. في 320 عشرتان، وفي 302 لا عشرات. أما 230 ففيه مئات أقل.'),
    recap: words('La place d’un chiffre donne sa valeur. Pour comparer des nombres de même longueur, commence à gauche et avance jusqu’au premier chiffre différent.', 'A digit’s place gives its value. To compare numbers of the same length, start on the left and find the first digit that differs.', 'تحدّد منزلة الرقم قيمته. لمقارنة عددين لهما عدد الأرقام نفسه، ابدأ من اليسار حتى تصل إلى أول رقم مختلف.'),
  },
  G01: {
    visual: 'tiles',
    scenario: words('On prépare une bordure pour un carreau de la cour. Vérifions sa forme avant de mesurer le tour.', 'We’re making a border for a tile in the courtyard. Let’s check its shape before measuring around it.', 'نجهّز إطارا لبلاطة في الساحة. لنحدّد شكلها قبل قياس محيطها.'),
    see: words('Un carré possède 4 côtés égaux et 4 angles droits. En le tournant, ses côtés et ses angles gardent leurs mesures.', 'A square has 4 equal sides and 4 right angles. Turning it keeps the side lengths and angles the same.', 'للمربع 4 أضلاع متساوية و4 زوايا قائمة. عند تدويره تبقى أطوال أضلاعه وقياسات زواياه كما هي.'),
    example: [
      words('La longueur d’un côté du carreau est 5 cm.', 'One side of the tile is 5 cm long.', 'طول ضلع واحد من البلاطة 5 cm.'),
      words('Pour faire le tour, prends la longueur de chaque côté : 5 + 5 + 5 + 5.', 'To go around the tile, add every side: 5 + 5 + 5 + 5.', 'لإيجاد المحيط، اجمع أطوال الأضلاع: 5 + 5 + 5 + 5.'),
      words('Les 4 côtés sont égaux : 4 × 5 = 20 cm.', 'All 4 sides are equal: 4 × 5 = 20 cm.', 'الأضلاع الـ 4 متساوية: 4 × 5 = 20 cm.'),
    ],
    task: words('Tourne le carré, puis retrouve ce même carré parmi les formes.', 'Turn the square, then find that same square among the shapes.', 'أدر المربع، ثم اعثر على المربع نفسه بين الأشكال.'),
    checked: words('Une tuile carrée a des côtés de 3 cm. Quel est son périmètre ?', 'A square tile has sides of 3 cm. What is its perimeter?', 'طول ضلع بلاطة مربعة 3 cm. ما محيطها؟'),
    options: ['6 cm', '9 cm', '12 cm'], correct: '12 cm',
    explain: words('Fais le tour des 4 côtés : 3 + 3 + 3 + 3 = 12 cm.', 'Go around all 4 sides: 3 + 3 + 3 + 3 = 12 cm.', 'اجمع الأضلاع الـ 4: 3 + 3 + 3 + 3 = 12 cm.'),
    recap: words('Pour reconnaître un carré, vérifie ses 4 côtés égaux et ses 4 angles droits. Son périmètre vaut 4 fois la longueur d’un côté.', 'To recognize a square, check for 4 equal sides and 4 right angles. Its perimeter is 4 times the length of one side.', 'للتعرّف على المربع، تحقّق من تساوي أضلاعه الـ 4 ومن زواياه القائمة الـ 4. محيطه يساوي 4 أضعاف طول ضلعه.'),
  },
  M01: {
    visual: 'ribbon',
    scenario: words('Pour une fête, on mesure un ruban avec une règle. Une même longueur s’écrit de plusieurs façons.', 'For a celebration, we measure ribbon with a ruler. The same length can be written in different units.', 'نقيس شريطا لحفل باستعمال المسطرة. يمكن كتابة الطول نفسه بوحدات مختلفة.'),
    see: words('Un mètre correspond à 10 décimètres ou 100 centimètres. Observe les 10 intervalles égaux de la règle.', 'One metre equals 10 decimetres or 100 centimetres. Look at the ruler’s 10 equal intervals.', 'المتر الواحد يساوي 10 ديسيمترات أو 100 سنتيمتر. لاحظ المسافات الـ 10 المتساوية على المسطرة.'),
    example: [
      words('Sur la règle, chaque bande mesure 10 cm.', 'On the ruler, each strip is 10 cm long.', 'على المسطرة، طول كل قطعة 10 cm.'),
      words('Pour mesurer 3 dm, place 3 bandes de 10 cm bout à bout.', 'To measure 3 dm, place 3 strips of 10 cm end to end.', 'لقياس 3 dm، ضع 3 قطع طول كل منها 10 cm متتالية.'),
      words('Additionne les bandes : 10 + 10 + 10 = 30 cm. Ainsi, 3 dm = 30 cm.', 'Add the strips: 10 + 10 + 10 = 30 cm. So 3 dm = 30 cm.', 'اجمع أطوال القطع: 10 + 10 + 10 = 30 cm. إذن 3 dm = 30 cm.'),
    ],
    task: words('Place assez de bandes pour former un ruban de 40 cm. Chaque bande mesure 10 cm.', 'Place enough strips to make a 40 cm ribbon. Each strip is 10 cm long.', 'ضع عددا كافيا من القطع لتكوين شريط طوله 40 cm. طول كل قطعة 10 cm.'),
    checked: words('La corde mesure 200 cm. Combien cela fait-il en mètres ?', 'The rope is 200 cm long. How many metres is that?', 'طول الحبل 200 cm. كم يساوي بالمتر؟'),
    options: ['2 m', '20 m', '200 m'], correct: '2 m',
    explain: words('Chaque groupe de 100 cm fait 1 m. 200 ÷ 100 = 2 m.', 'Each group of 100 cm makes 1 m. 200 ÷ 100 = 2 m.', 'كل مجموعة من 100 cm تساوي 1 m. إذن 200 ÷ 100 = 2 m.'),
    recap: words('Une conversion garde la même longueur. On multiplie vers une unité plus petite et on divise vers une unité plus grande.', 'A conversion keeps the length the same. Multiply when using a smaller unit and divide when using a larger unit.', 'يبقى الطول نفسه عند التحويل. نضرب عند الانتقال إلى وحدة أصغر، ونقسم عند الانتقال إلى وحدة أكبر.'),
  },
};
