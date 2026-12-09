from dsl import *

SCENES = []
# subtitles show the real spelling of words respelled for the voice
CAPTION_FIX = {"Oh-peck": "OPEC", "H H I": "HHI", "C R four": "CR4", "C R three": "CR3", "C R five": "CR5",
               "Coor-noh": "Cournot", "Shoom-payter": "Schumpeter", "Gal-brayth": "Galbraith", "maxi-min": "maximin",
               "U A E": "UAE", "U K": "UK", "R and D": "R&D"}


def scene(*beats):
    SCENES.append(list(beats))


# 1 ─ Intro
scene(
    S("Hey! Okay, so today we're doing chapter fourteen: oligopoly.",
      W("Chapter 14", id="ch", x=960, y=250, size=70, color=GRAY, align="center"),
      W("OLIGOPOLY", id="olig", x=960, y=340, size=150, font="bold", align="center"),
      U("olig", RED, double=True)),
    S("Quick question before we start. When you need a ride in the US, which apps do you open? Probably Uber or Lyft. "
      "Your phone's operating system? It's iOS or Android. And in Turkey, your mobile line is pretty much Turkcell, Vodafone, or Turk Telekom.",
      W("Ride apps:  Uber  /  Lyft", id="e1", x=360, y=620, size=56, color=BLUE, at=0.15),
      W("Phone OS:  iOS  /  Android", id="e2", x=360, y=720, size=56, color=BLUE, at=0.4),
      W("Mobile lines in Turkey:  Turkcell / Vodafone / Turk Telekom", id="e3", x=360, y=820, size=56, color=BLUE, at=0.62)),
    S("See the pattern? Just a few big players run the whole show. That, my friend, is an oligopoly. Let's break it down properly.",
      BX((350, 615, 1600, 885), ORANGE, pad=8),
      W("just a FEW big players!", id="few", x=1630, y=515, size=54, color=ORANGE, align="center"),
      U("few/FEW", ORANGE)),
)

# 2 ─ What is an oligopoly
scene(
    S("So, what is an oligopoly? First: it's a market with a few dominant firms. Not one, like a monopoly. Not thousands, like wheat farmers. Just a few.",
      T("What is an oligopoly?"),
      W("1.  A FEW dominant firms", id="p1", y=220),
      U("p1/FEW", RED)),
    S("Second, the products can be similar, like cars, where a Toyota and a Ford are different but close substitutes. "
      "Or they can be homogeneous, basically identical, like aluminum. Aluminum is aluminum.",
      W("2.  Products: similar (cars)  or  identical (aluminum)", id="p2"),
      U("p2/similar (cars)", BLUE, at=0.15), U("p2/identical (aluminum)", BLUE, at=0.55)),
    S("And third, and this is the big one: interdependence. Every firm watches what the others do before it decides anything.",
      W("3.  INTERDEPENDENCE", id="p3", color=RED),
      HL("p3"), W("<- the big one!", id="big", x="after:p3", size=46, color=GRAY)),
    S("Think about airlines on the Istanbul to Ankara route. If one airline slashes its fares, does the other one just sit there? No way. It reacts. "
      "And the first airline knows it will react. That's interdependence.",
      W("Airline A:  cuts fares", id="aa", x=180, y=600, color=BLUE, size=52),
      A(("aa", "r"), (1040, 625), INK),
      W("Airline B:  \"we'll match that!\"", id="ab", x=1060, y=600, color=RED, size=52),
      A((1300, 680), (520, 680), INK, curve=-0.12, at=0.7),
      W("...and A KNEW B would react", id="knew", x=960, y=745, size=44, color=GRAY, align="center")),
    S("Other everyday examples: domestic airlines, toothpaste, and baby diapers. And if there are only two dominant firms, we call it a duopoly. "
      "Think Airbus and Boeing in big passenger jets.",
      W("Also: domestic airlines, toothpaste, baby diapers", id="oth", x=140, y=830, size=50),
      W("Only 2 firms = DUOPOLY  (Airbus vs Boeing)", id="duo", x=140, y=920, size=54, color=PURPLE),
      U("duo/DUOPOLY", PURPLE, double=True)),
)

# 3 ─ Market structures table
scene(
    S("Here's how oligopoly compares to the other market structures you've already seen.",
      T("Where does oligopoly fit?"),
      TB("t", 60, 190, [370, 150, 290, 170, 520, 290], 112,
         [["", "Firms", "Product", "Entry", "Distinguished by", "Example"],
          ["Perfect comp.", "Many", "Identical", "Easy", "Market sets price", "Wheat farmer"],
          ["Monopoly", "One", "Unique", "No", "Limited by demand", "Public utility"],
          ["Monopolistic comp.", "Many", "Differentiated", "Easy", "Price & quality comp.", "Restaurants"],
          ["Oligopoly", "Few", "Either", "Limited", "Strategic behavior", "Cars, aluminum"]], size=40)),
    S("Perfect competition: many firms, identical products, easy entry, and the market sets the price. Monopoly: one firm, and nobody else can get in. "
      "Monopolistic competition: many firms selling differentiated stuff, like restaurants.",
      U("t.r1c0", GREEN, at=0.05), U("t.r2c0", GREEN, at=0.45), U("t.r3c0", GREEN, at=0.72)),
    S("And oligopoly: a few firms, products can be either similar or identical, entry is limited, and price is a real decision. "
      "But what truly sets it apart is this: strategic behavior. The firms are basically playing a game against each other.",
      BX("t.row4", RED, pad=4, at=0.0), C("t.r4c4", RED, at=0.55, pad=10),
      W("they play a GAME!", id="game", x=1340, y=880, size=56, color=RED, at=0.75)),
)

# 4 ─ Market concentration
scene(
    S("Okay. So how do we actually measure whether a market is dominated by a few firms? We talk about market concentration.",
      T("Market concentration")),
    S("If a small number of firms control a large share of the market, we say that market is concentrated.",
      W("Few firms control a big share  ->  CONCENTRATED market", id="def", y=220),
      U("def/CONCENTRATED", RED)),
    S("Picture a line. On one end, perfect competition, the least concentrated market. On the other end, monopoly, the most concentrated one possible.",
      L([[(220, 560), (1700, 560)]], INK, 6),
      L([[(1680, 540), (1705, 560), (1680, 580)]], INK, 6),
      W("Perfect competition", id="pc", x=150, y=600, size=48, color=GREEN),
      W("(least concentrated)", x=170, y=660, size=40, color=GRAY),
      W("Monopoly", id="mono", x=1530, y=600, size=48, color=RED),
      W("(most concentrated)", x=1430, y=660, size=40, color=GRAY)),
    S("Oligopoly sits somewhere over here, on the concentrated side.",
      W("oligopoly", id="ol", x=1200, y=410, size=54, color=PURPLE, align="center"),
      A((1200, 480), (1200, 550), PURPLE),
      L([[(1200, 545), (1200, 575)]], PURPLE, 8)),
    S("We have two tools to measure concentration: the concentration ratio, and the H H I. Let's do them one at a time.",
      W("Two tools:   1) Concentration ratio (CR)     2) HHI", id="tools", x=150, y=800, size=56, color=BLUE),
      C("tools/1) Concentration ratio (CR)", ORANGE, at=0.3), C("tools/2) HHI", ORANGE, at=0.6)),
)

# 5 ─ Concentration ratio
scene(
    S("The concentration ratio is just the sum of the market shares of the biggest n firms in an industry.",
      T("Concentration ratio  CR(n)"),
      W("CR(n)  =  S1 + S2 + ... + Sn", id="f", x=960, y=220, size=80, font="bold", align="center"),
      W("(S = market share of each of the top n firms)", x=960, y=330, size=42, color=GRAY, align="center")),
    S("Usually we look at the top four firms. That's C R four. Sometimes people use C R three or C R five.",
      W("Usually CR(4) = top 4 firms   (sometimes CR(3), CR(5))", id="u4", x=140, y=430),
      U("u4/CR(4)", RED)),
    S("Quick example. Say the four biggest phone makers in some country have shares of thirty, twenty five, fifteen, and ten percent.",
      W("Example:  30% + 25% + 15% + 10%", id="ex", x=140, y=560, size=58, color=BLUE)),
    S("Add them up: eighty percent. So C R four equals eighty percent.",
      W("= 80%", id="r80", x="after:ex", size=64, color=GREEN, font="bold"),
      C("r80", GREEN)),
    S("There's no strict rule, but here's a rule of thumb: a C R four above forty percent can be taken as a sign of oligopoly. Eighty percent? Definitely oligopoly.",
      W("Rule of thumb:  CR(4) > 40%   ->   sign of oligopoly", id="rt", x=140, y=740, size=56, color=RED),
      HL("rt"), K("r80", GREEN, at=0.7)),
)

# 6 ─ Table 14.1
scene(
    S("Here's some real data from the United States in two thousand two: the share of sales that went to the largest firms in each industry.",
      T("Real data: USA, 2002"),
      TB("t", 90, 190, [560, 230, 230, 240], 92,
         [["Industry", "Top 4", "Top 8", "# firms"],
          ["Primary copper", "99%", "100%", "10"],
          ["Cigarettes", "95%", "99%", "15"],
          ["Laundry equipment", "93%", "100%", "13"],
          ["Breweries", "90%", "94%", "344"],
          ["Light bulbs", "89%", "94%", "57"],
          ["Breakfast cereal", "82%", "93%", "45"],
          ["Motor vehicles", "81%", "91%", "308"]], size=42)),
    S("Primary copper: the top four firms had ninety nine percent. Cigarettes: ninety five.",
      C("t.r1c1", RED, at=0.1, pad=8), C("t.r2c1", RED, at=0.6, pad=8)),
    S("Now look at breweries. Three hundred forty four firms! Sounds super competitive, right? But the top four still had ninety percent of the market. "
      "So lots of firms does not mean lots of competition.",
      C("t.r4c3", BLUE, at=0.05, pad=8), C("t.r4c1", RED, at=0.4, pad=8),
      W("many firms", id="nc", x=1630, y=470, size=54, color=RED, align="center", at=0.7),
      W("=/= competitive!", id="nc2", x=1630, y=540, size=54, color=RED, align="center"),
      U("nc2", RED), A((1500, 520), (1360, 520), RED)),
    S("Same story with cars: three hundred and eight firms, but the top four had eighty one percent.",
      BX("t.row7", ORANGE, pad=3)),
)

# 7 ─ Oligopolies around you
scene(
    S("Your textbook gives some nice recent examples. In music, about eighty three percent of what was produced and sold in the US in twenty twenty two "
      "came from just three studios: Universal, Sony, and Warner.",
      T("Oligopolies around you"),
      W("Music:  Universal + Sony + Warner  =  about 83%  (US, 2022)", id="m", y=230, color=BLUE),
      C("m/about 83%", RED, at=0.75)),
    S("The competition between them is intense, but it's mostly about finding new talent and marketing that talent.",
      W("-> they compete for new talent & marketing", id="m2", x=200, size=46, color=GRAY)),
    S("Ride hailing: Uber and Lyft together had about ninety five percent of the US market in twenty twenty three. "
      "That's basically a duopoly, and they fight hard for both drivers and passengers.",
      W("Ride-hailing:  Uber + Lyft  =  about 95%  (US, 2023)", id="r", color=BLUE),
      C("r/about 95%", RED, at=0.4),
      W("-> basically a duopoly! they fight for drivers & riders", id="r2", x=200, size=46, color=GRAY)),
    S("And airlines, where on some routes the price competition gets really fierce.",
      W("Airlines:  fierce price wars on some routes", id="a", color=BLUE),
      U("a/fierce price wars", RED)),
)

# 8 ─ UK and the weakness of CR
scene(
    S("Quick side note. In the U K, the legal definition of a monopoly is a firm with more than twenty five percent market share. "
      "So you don't need a hundred percent to be treated as a monopoly in law.",
      T("The problem with CR"),
      W("UK law:  more than 25% share  =  \"monopoly\" position", id="uk", y=220, color=PURPLE),
      U("uk/more than 25% share", PURPLE)),
    S("Now, here's where the concentration ratio has a weakness. Look at two industries.",
      L([[(140, 330), (1780, 330)]], GRAY, 3)),
    S("Industry X: four firms with twenty percent each. Industry Y: one giant with sixty five percent, and three small firms with five percent each.",
      W("Industry X:   20,  20,  20,  20", id="x", x=180, y=400, size=60),
      W("Industry Y:   65,   5,   5,   5", id="y", x=180, y=520, size=60)),
    S("C R four for X: eighty. And C R four for Y: also eighty. The exact same number!",
      W("CR(4) = 80%", id="cx", x=1000, y=400, size=60, color=BLUE, at=0.0),
      W("CR(4) = 80%", id="cy", x=1000, y=520, size=60, color=BLUE, at=0.4),
      W("same?!", id="same", x=1450, y=455, size=64, color=RED, font="bold", at=0.8)),
    S("But obviously Y is way more concentrated. One firm basically runs that market. C R completely misses it. So we need a better tool.",
      C("y/65", RED, at=0.1, pad=10),
      W("Y is FAR more concentrated  ->  CR can't see it!", id="miss", x=180, y=700, size=58, color=RED),
      U("miss/CR can't see it!", RED, double=True)),
)

# 9 ─ HHI
scene(
    S("Enter the Herfindahl Hirschman Index, the H H I. You take every firm's market share, square it, and add them all up.",
      T("Herfindahl-Hirschman Index (HHI)"),
      W("HHI  =  S1² + S2² + ... + Sm²", id="f", x=960, y=220, size=84, font="bold", align="center"),
      W("square EVERY firm's share, then add", id="f2", x=960, y=335, size=48, color=GRAY, align="center"),
      U("f2/EVERY", RED)),
    S("It always lands between zero and ten thousand.",
      W("always between  0  and  10,000", id="rng", x=960, y=420, size=54, color=BLUE, align="center"),
      BX("rng", BLUE)),
    S("Example: four firms with market shares of forty, thirty, fifteen, and fifteen percent.",
      W("Shares:  40%,  30%,  15%,  15%", id="sh", x=140, y=550, size=60)),
    S("Forty squared is sixteen hundred. Thirty squared, nine hundred. Fifteen squared is two twenty five, and we have that twice.",
      W("HHI = 40² + 30² + 15² + 15²", id="s1", x=140, y=660, size=60),
      W("= 1,600 + 900 + 225 + 225", id="s2", x=320, y=760, size=60)),
    S("Add them up and we get... two thousand five hundred ninety. Hmm. Wait, that's not right. Let me redo it. "
      "Sixteen hundred plus nine hundred is twenty five hundred, plus four fifty: two thousand nine hundred fifty. There we go.",
      W("= 2,590", id="wrong", x=320, y=860, size=64),
      X("wrong", RED, at=0.25),
      W("oops!", id="oops", x="after:wrong", size=48, color=RED, at=0.3),
      W("= 2,950", id="right", x=700, y=860, size=70, color=GREEN, font="bold", at=0.75),
      C("right", GREEN)),
)

# 10 ─ HHI extremes
scene(
    S("Let's look at two extremes. Imagine one million firms, all exactly the same size.",
      T("HHI: the two extremes"),
      W("1,000,000 equal firms:", id="a", y=220, color=BLUE)),
    S("Square each tiny share, add up a million of them, and you get an H H I of zero point zero one. Basically zero. Super competitive.",
      W("HHI = 1,000,000 x (100 / 1,000,000)² = 0.01", id="a2", x=200, size=56),
      W("~ 0  ->  super competitive", id="a3", x="after:a2", size=48, color=GREEN)),
    S("Now a pure monopoly. One firm with one hundred percent of the market. One hundred squared is ten thousand. The maximum.",
      W("Pure monopoly:   100² = 10,000   (the max!)", id="mo", y=470, color=RED),
      C("mo/10,000", RED, at=0.7)),
    S("Quick note: you can also use shares as decimals, like zero point four instead of forty. "
      "Then multiply the result by ten thousand to get the same scale. Both methods are valid.",
      W("Decimals:  0.4² + 0.3² + 0.15² + 0.15² = 0.295  ->  x 10,000 = 2,950", id="dec", x=140, y=590, size=48, color=PURPLE),
      U("dec/2,950", PURPLE)),
    S("And notice how H H I fixes our earlier problem. Industry X: four times twenty squared is sixteen hundred. "
      "Industry Y: sixty five squared, plus three times five squared, is four thousand three hundred.",
      W("Industry X:  4 x 20² = 1,600", id="hx", x=140, y=720, size=58),
      W("Industry Y:  65² + 3 x 5² = 4,300", id="hy", x=140, y=820, size=58)),
    S("Now Y clearly shows up as more concentrated. H H I sees what C R missed.",
      C("hy/4,300", RED, at=0.0), W("HHI sees it!", id="sees", x=1250, y=770, size=64, color=GREEN, font="bold"), K("sees", GREEN)),
)

# 11 ─ Merger guidelines
scene(
    S("This isn't just homework math. The US Department of Justice and the Federal Trade Commission use H H I when they decide whether to allow a merger.",
      T("HHI in real life: merger rules"),
      W("US DOJ + FTC Merger Guidelines (2023)", id="g", x=960, y=215, size=52, color=GRAY, align="center")),
    S("According to their twenty twenty three guidelines, a market with an H H I above eighteen hundred is highly concentrated. "
      "And an increase of more than a hundred points is a significant increase.",
      W("HHI above 1,800  ->  HIGHLY concentrated", id="h1", x=140, y=310, color=RED),
      W("HHI rises by more than 100 points  ->  significant", id="h2", x=140, y=400, color=RED),
      U("h1/1,800", RED, at=0.4), U("h2/more than 100 points", RED, at=0.8)),
    S("So if a merger creates or strengthens a highly concentrated market, and pushes H H I up by more than a hundred points, "
      "it's presumed to substantially lessen competition. "
      "Same if the merged firm ends up with more than thirty percent market share, again with that hundred point increase.",
      W("-> presumed to substantially lessen competition", id="h3", x=200, y=490, size=50, color=INK),
      W("also: merged firm with more than 30% share (+100 pts)", id="h4", x=200, y=570, size=50, color=INK, at=0.65)),
    S("Let's test it. Back to our forty, thirty, fifteen, fifteen market, with an H H I of two thousand nine hundred fifty. "
      "Now say the two small firms merge into one firm with thirty percent.",
      L([[(140, 660), (1780, 660)]], GRAY, 3),
      W("Merger:  15 + 15 -> 30   =>  shares 40, 30, 30", id="mg", x=140, y=690, size=56, color=BLUE)),
    S("New H H I: sixteen hundred, plus nine hundred, plus nine hundred: thirty four hundred. "
      "It jumped by four hundred fifty points, in a market that was already highly concentrated. Regulators would presume this merger hurts competition.",
      W("HHI:  2,950  ->  3,400   (+450 points!)", id="mh", x=140, y=790, size=60),
      C("mh/(+450 points!)", RED, at=0.45),
      W("Presumed anti-competitive!", id="bad", x=1060, y=900, size=60, color=RED, font="bold", at=0.7),
      BX("bad", RED)),
)

# 12 ─ Turkish banks
scene(
    S("Here's a real study of the banking sector in Turkey, from two thousand two to two thousand ten.",
      T("Example: banking in Turkey"),
      TB("t", 300, 190, [220, 260, 260, 260, 300], 88,
         [["Year", "# banks", "CR3", "CR5", "HHI"],
          ["2002", "54", "40.4%", "58.4%", "855"],
          ["2004", "48", "42.6%", "59.2%", "932"],
          ["2006", "46", "42.2%", "62.6%", "954"],
          ["2008", "45", "40.8%", "62.4%", "942"],
          ["2010", "45", "41.0%", "62.8%", "965"]], size=44),
      W("(share of total assets)", x=960, y=730, size=38, color=GRAY, align="center")),
    S("The number of banks fell from fifty four to forty five, and the top five banks held around sixty percent of total assets.",
      C("t.r1c1", BLUE, at=0.05, pad=6), C("t.r5c1", BLUE, at=0.3, pad=6), BX("t.col3", RED, pad=2, at=0.6)),
    S("So by concentration ratio, this looks fairly concentrated. But check the H H I. It stays under a thousand the whole time.",
      BX("t.col4", GREEN, pad=2, at=0.45)),
    S("Way below the eighteen hundred threshold. Why? Because no single bank is a giant; the shares are spread out among several big banks. "
      "That's exactly why we look at both measures.",
      W("CR5 about 60%  but  HHI under 1,000  ->  NOT \"highly concentrated\"", id="c", x=110, y=820, size=52, color=PURPLE),
      W("-> always check BOTH measures", id="both", x=110, y=920, size=52, color=RED, at=0.7), U("both/BOTH", RED)),
)

# 13 ─ How do oligopolists decide
scene(
    S("Now, how do oligopolists actually choose their price and output? In other market structures we just said: set marginal revenue equal to marginal cost. Done.",
      T("How do oligopolists decide?"),
      W("Usual rule:   MR = MC", id="r", x=960, y=240, size=72, align="center")),
    S("But in an oligopoly that's not the whole story, because what's best for me depends on what my rivals do.",
      W("...but my best move depends on my RIVALS!", id="r2", x=960, y=350, size=58, color=RED, align="center"),
      U("r2/RIVALS!", RED, double=True)),
    S("So economists use different models for different kinds of oligopoly behavior. And the most famous toolkit is game theory.",
      W("-> different models for different behavior", id="m", x=200, y=480, size=52, color=GRAY),
      W("GAME THEORY", id="gt", x=960, y=580, size=100, font="bold", color=BLUE, align="center"),
      C("gt", ORANGE)),
    S("Game theory analyzes the choices of firms, people, and even governments, who are each trying to do the best for themselves "
      "while anticipating and reacting to what the others do. Perfect for oligopoly, because it's all about strategy.",
      W("= choices made while ANTICIPATING & REACTING to others", id="d", x=960, y=760, size=54, align="center"),
      W("firms  -  people  -  governments", id="d2", x=960, y=860, size=48, color=GRAY, align="center")),
)

# 14 ─ Prisoners' dilemma story
scene(
    S("The most famous game of all: the prisoners' dilemma. Two suspects, Ginger and Rocky, are accused of robbing a local shop together. But the evidence is shaky.",
      T("The Prisoners' Dilemma"),
      W("Ginger & Rocky: did they rob the shop?  Evidence is shaky...", id="s", y=220, size=52)),
    S("The police separate them, so they can't talk to each other, and each one gets the same deal from the district attorney.",
      W("Separated  ->  they can't cooperate", id="sep", size=52, color=RED), U("sep/can't cooperate", RED)),
    S("If both confess, they each get five years for armed robbery. If neither confesses, they're only convicted of shoplifting: one year each.",
      W("Both confess          ->   5 years each", id="b1", x=200, y=470, color=INK),
      W("Neither confesses   ->   1 year each", id="b2", x=200, y=570, color=INK)),
    S("But if one confesses and the other doesn't, the one who confesses goes free, and the silent one gets seven years.",
      W("Only one confesses  ->   he/she goes FREE,", id="b3", x=200, y=670),
      W("the silent one gets 7 years!", id="b4", x=780, y=760, color=RED),
      C("b3/FREE", GREEN, at=0.3), U("b4/7 years!", RED, at=0.7)),
)

# 15 ─ PD matrix
scene(
    S("We can put all of this into a payoff matrix: a table that shows each player's strategies and what they get from every combination.",
      T("The payoff matrix"),
      M("m", 640, 300, 420, 170, ["Don't confess", "Confess"], ["Don't confess", "Confess"],
        [[("G: 1 yr", "R: 1 yr"), ("G: 7 yrs", "R: free")], [("G: free", "R: 7 yrs"), ("G: 5 yrs", "R: 5 yrs")]],
        "Ginger", "Rocky", c1=BLUE, c2=RED, style="diag", fs=46)),
    S("Put yourself in Ginger's shoes. Suppose Rocky does not confess. If Ginger stays silent: one year. If she confesses: she goes free. Free beats one year, so she confesses.",
      W("If Rocky stays silent:  1 yr  vs  free  ->  confess", id="g1", x=140, y=700, size=48, color=BLUE, at=0.1),
      C("m.r1c0.a", BLUE, at=0.6, pad=8)),
    S("Now suppose Rocky does confess. Staying silent gets her seven years. Confessing gets her five. Five is better than seven, so again, she confesses.",
      W("If Rocky confesses:  7 yrs  vs  5 yrs  ->  confess", id="g2", x=140, y=780, size=48, color=BLUE, at=0.1),
      C("m.r1c1.a", BLUE, at=0.6, pad=8)),
    S("So no matter what Rocky does, Ginger confesses. And Rocky is in exactly the same situation, so he confesses too.",
      W("Either way -> CONFESS. Same for Rocky!", id="g3", x=140, y=860, size=52, color=RED), U("g3/CONFESS", RED)),
    S("Result: both confess and get five years each. Even though if they'd both kept quiet, they would only get one year each! "
      "That's the dilemma. Each acting in their own interest makes both of them worse off.",
      BX("m.r1c1", RED, pad=6, at=0.0),
      C("m.r0c0", GREEN, pad=4, at=0.35),
      W("silent + silent:", id="bb0", x=1510, y=330, size=46, color=GREEN, at=0.45),
      W("better for BOTH!", id="bb", x=1510, y=390, size=46, color=GREEN), U("bb/BOTH!", GREEN)),
)

# 16 ─ Dominant strategy
scene(
    S("What Ginger and Rocky had is called a dominant strategy: a strategy that gives a better outcome no matter what the other player does.",
      T("Dominant strategy"),
      W("Dominant strategy:", id="d", y=230, size=60, color=RED, font="bold"),
      W("better outcome NO MATTER WHAT the other player does", id="d2", x=200, size=54),
      U("d2/NO MATTER WHAT", RED)),
    S("And when every player plays their dominant strategy, we reach a dominant strategy equilibrium. In the prisoners' dilemma, that's confess, confess.",
      W("Dominant strategy equilibrium:", id="e", y=470, size=60, color=BLUE, font="bold"),
      W("everyone plays their dominant strategy  ->  (Confess, Confess)", id="e2", x=200, size=54),
      C("e2/(Confess, Confess)", BLUE, at=0.75)),
    S("A real life example: studying for an exam graded on a curve. If everyone studied a bit less, the curve would stay the same and everyone would sleep more. "
      "But each student alone is always better off studying more. So everyone studies hard, the grades end up the same, and everyone is tired.",
      W("Curved exam:  studying MORE is dominant", id="x", x=140, y=760, size=54, color=PURPLE),
      W("-> same grades, less sleep for everyone!", id="x2", x=200, y=850, size=50, color=GRAY)),
)

# 17 ─ Advertising game
scene(
    S("Here's the same logic in business. Two firms, A and B, each decide whether to advertise.",
      T("Oligopoly game: advertise or not?"),
      M("m", 620, 300, 430, 170, ["Don't advertise", "Advertise"], ["Don't advertise", "Advertise"],
        [[("A: +$50,000", "B: +$50,000"), ("A: -$25,000", "B: +$75,000")], [("A: +$75,000", "B: -$25,000"), ("A: +$10,000", "B: +$10,000")]],
        "Firm A", "Firm B", c1=BLUE, c2=RED, style="diag", fs=42)),
    S("If B doesn't advertise, A should advertise: seventy five thousand beats fifty thousand.",
      C("m.r1c0.a", BLUE, pad=8, at=0.3)),
    S("If B does advertise, A should still advertise: a ten thousand profit beats a twenty five thousand loss.",
      C("m.r1c1.a", BLUE, pad=8, at=0.4),
      W("A: ADVERTISE either way (dominant!)", id="ad", x=140, y=700, size=52, color=BLUE)),
    S("So advertising is A's dominant strategy, and by the same logic it's B's too. Both advertise and earn only ten thousand each, instead of fifty thousand each if they both held back.",
      W("B: same logic  ->  both advertise  ->  $10,000 each", id="bd", x=140, y=780, size=52, color=RED, at=0.25),
      BX("m.r1c1", RED, pad=6, at=0.55), C("m.r0c0", GREEN, pad=4, at=0.8)),
    S("This is why giants like Coca Cola and Pepsi spend fortunes on ads. A lot of that spending just cancels out.",
      W("Coke vs Pepsi: ad budgets cancel each other out!", id="cp", x=140, y=880, size=52, color=PURPLE), U("cp/cancel", PURPLE)),
)

# 18 ─ Collusion
scene(
    S("So if competing makes them both worse off, why don't firms just agree to cooperate? That's called collusion: firms agree on what quantities to produce, or what prices to charge, to limit competition.",
      T("Collusion & cartels"),
      W("Collusion = firms AGREE on quantities or prices", id="c", y=220, size=56),
      U("c/AGREE", RED)),
    S("If the agreement is implicit, nobody signs anything, they just quietly follow the same pattern, that's tacit collusion. "
      "Think of gas stations on the same street whose prices always seem to move together.",
      W("Tacit collusion = an IMPLICIT agreement", id="t", size=56, color=BLUE),
      W("e.g. gas stations whose prices always move together", id="t2", x=200, size=46, color=GRAY)),
    S("According to our slides, all kinds of collusion between firms are illegal.",
      W("ILLEGAL!", id="il", x=1500, y=320, size=80, color=RED, font="bold", align="center"), BX("il", RED)),
    S("And a cartel is a group of firms that formally gets together and makes joint price and output decisions, to maximize the sum of their profits. "
      "In other words, they act like one big monopoly. Cartels are illegal in many countries.",
      W("Cartel = firms jointly set price & output", id="k", x=140, y=620, size=58, color=PURPLE),
      W("->  they act like ONE MONOPOLY", id="k2", x=200, y=720, size=58, color=PURPLE),
      HL("k2/ONE MONOPOLY")),
)

# 19 ─ OPEC
scene(
    S("The most famous cartel is Oh-peck, the Organization of the Petroleum Exporting Countries. It was formed in nineteen sixty by Iran, Iraq, Kuwait, Saudi Arabia, and Venezuela.",
      T("OPEC: the famous cartel"),
      W("1960:  Iran, Iraq, Kuwait, Saudi Arabia, Venezuela", id="a", y=220, size=52)),
    S("By nineteen seventy three, more had joined: Qatar, Indonesia, Libya, the U A E, Algeria, Nigeria, Ecuador, and Gabon. "
      "Together they control about three quarters of the world's oil reserves.",
      W("by 1973:  + Qatar, Indonesia, Libya, UAE, Algeria, Nigeria, Ecuador, Gabon", id="b", size=46),
      W("control about 3/4 of the world's oil reserves!", id="c", size=54, color=RED),
      U("c/about 3/4", RED)),
    S("Starting around nineteen seventy, Oh-peck began cutting production. And during nineteen seventy three and seventy four, the price of crude oil jumped about four hundred percent!",
      L([[(260, 620), (260, 990)], [(260, 990), (900, 990)]], INK, 5),
      W("oil price", x=150, y=575, size=40, color=GRAY),
      W("1972", x=280, y=1000, size=36, color=GRAY), W("1975", x=780, y=1000, size=36, color=GRAY),
      L([[(270, 930), (420, 925), (520, 905), (600, 760), (680, 690), (880, 680)]], RED, 7, at=0.55),
      W("+400%!", id="p4", x=960, y=640, size=80, color=RED, font="bold", at=0.8)),
    S("That's cartel power: cut output, push prices up, exactly like a monopoly would.",
      W("cut output -> price up", id="cp", x=1100, y=800, size=58, color=PURPLE), BX("cp", PURPLE)),
)

# 20 ─ Quotas
scene(
    S("Cartels work by giving each member a production quota. Here are Oh-peck's quotas from June two thousand eight, in million barrels per day.",
      T("OPEC quotas, June 2008"),
      TB("t", 160, 190, [360, 170, 360, 170], 82,
         [["Country", "mb/d", "Country", "mb/d"],
          ["Saudi Arabia", "8.90", "Kuwait", "2.55"],
          ["Iran", "3.80", "Libya", "1.70"],
          ["Venezuela", "2.50", "Indonesia", "0.85"],
          ["UAE", "2.58", "Algeria", "1.35"],
          ["Nigeria", "2.16", "Qatar", "0.83"],
          ["Angola", "1.90", "Ecuador", "0.52"]], size=42)),
    S("Saudi Arabia, the biggest producer, at eight point nine million barrels a day. Ecuador at just about half a million.",
      C("t.r1c1", RED, pad=8, at=0.1), C("t.r6c3", BLUE, pad=8, at=0.65)),
    S("And this is still going on today. At the end of November twenty twenty five, Oh-peck plus agreed to keep its group-wide output quotas for twenty twenty six steady, "
      "and agreed on a mechanism to assess each member's maximum production capacity.",
      W("Nov 30, 2025:", id="n", x=1330, y=260, size=48, color=GRAY),
      W("OPEC+ keeps", x=1330, y=330, size=52, color=PURPLE),
      W("2026 quotas", x=1330, y=395, size=52, color=PURPLE),
      W("steady", id="st", x=1330, y=460, size=52, color=PURPLE),
      W("+ checks each", x=1330, y=545, size=44, color=GRAY),
      W("member's capacity", x=1330, y=600, size=44, color=GRAY),
      U("st", PURPLE)),
)

# 21 ─ Cartel problem
scene(
    S("But every cartel has the same weakness. Each member is tempted to produce more than its quota.",
      T("The problem with EVERY cartel"),
      W("Each member is tempted to produce MORE", id="a", y=230, size=58), U("a/MORE", RED)),
    S("If you secretly pump extra oil while everyone else sticks to the deal, the price stays high, and you grab a bigger share of the total profit.",
      W("secretly produce extra  ->  price stays high  ->  bigger share for you", id="b", x=180, y=360, size=50, color=BLUE)),
    S("So there's always an incentive to cheat. And if everyone cheats, output goes up, the price falls, and the cartel falls apart.",
      W("INCENTIVE TO CHEAT", id="c", x=960, y=520, size=100, font="bold", color=RED, align="center"),
      C("c", RED),
      W("everyone cheats  ->  price falls  ->  cartel collapses", id="d", x=960, y=720, size=52, color=GRAY, align="center", at=0.6)),
)

# 22 ─ Jack & Jill
scene(
    S("Here's a classic example. Jack and Jill are the only two people selling water in town. Each can produce a high amount, forty gallons, or a low amount, thirty gallons.",
      T("Jack & Jill: a cartel game"),
      M("m", 640, 300, 420, 170, ["High: 40 gal", "Low: 30 gal"], ["High: 40 gal", "Low: 30 gal"],
        [[("Jill: $1,600", "Jack: $1,600"), ("Jill: $2,000", "Jack: $1,500")], [("Jill: $1,500", "Jack: $2,000"), ("Jill: $1,800", "Jack: $1,800")]],
        "Jill", "Jack", c1=BLUE, c2=RED, style="diag", fs=42)),
    S("If they both keep it low, like a cartel would, they each earn eighteen hundred dollars. Nice.",
      C("m.r1c1", GREEN, pad=4, at=0.3),
      W("<- the cartel deal", id="cd", x=1500, y=530, size=46, color=GREEN)),
    S("But look at Jill's temptation. If Jack stays low and she goes high, she earns two thousand instead of eighteen hundred.",
      C("m.r0c1.a", BLUE, pad=8, at=0.4)),
    S("And if Jack goes high, she's still better off going high: sixteen hundred instead of fifteen hundred.",
      C("m.r0c0.a", BLUE, pad=8, at=0.4)),
    S("Jack faces exactly the same choice. So both produce forty gallons and earn just sixteen hundred each. The cartel breaks down. It's the prisoners' dilemma all over again!",
      BX("m.r0c0", RED, pad=6, at=0.3),
      W("= the prisoners' dilemma again!", id="pd", x=960, y=860, size=58, color=RED, align="center", at=0.65), U("pd", RED)),
)

# 23 ─ Maximin
scene(
    S("Not every game gives players a dominant strategy. So how do they decide then? One option is a maxi-min strategy: choose the strategy that maximizes the minimum gain you can earn.",
      T("No dominant strategy? Try maximin"),
      W("Maximin = maximize your MINIMUM possible gain", id="d", y=215, size=54, color=RED)),
    S("Basically, check the worst case of each option, and pick the option with the best worst case. Safety first.",
      W("-> pick the option with the best WORST case", id="d2", x=200, y=290, size=48, color=GRAY),
      U("d2/WORST case", RED)),
    S("Look at this game. Player D actually has a dominant strategy: Right always gives D a hundred dollars, Left gives nothing.",
      M("m", 560, 490, 380, 140, ["Top", "Bottom"], ["Left", "Right"],
        [[("C: +$100", "D: $0"), ("C: +$100", "D: +$100")], [("C: -$10,000", "D: $0"), ("C: +$200", "D: +$100")]],
        "Player C", "Player D", c1=BLUE, c2=RED, style="diag", fs=40),
      BX("m.c1", RED, pad=4, at=0.75)),
    S("So if C trusts D to be rational, C should pick Bottom and win two hundred dollars.",
      C("m.r1c1.a", BLUE, pad=8, at=0.5)),
    S("But what if D makes a mistake and plays Left? Then Bottom costs C ten thousand dollars! "
      "Top's worst case is plus one hundred. Bottom's worst case is minus ten thousand. A maxi-min player picks Top. Boring, but safe.",
      C("m.r1c0.a", RED, pad=8, at=0.1),
      W("worst: +$100", id="w1", x=1370, y=540, size=46, color=GREEN, at=0.35),
      W("worst: -$10,000", id="w2", x=1370, y=680, size=46, color=RED, at=0.5),
      K("w1", GREEN, at=0.8)),
    S("It's like choosing a guaranteed pass over a risky shot at a higher grade.",
      W("guaranteed pass > risky shot at an A", id="gp", x=960, y=880, size=50, color=PURPLE, align="center")),
)

# 24 ─ Nash
scene(
    S("Now one of the most important ideas in all of economics, from the American mathematician John Nash, who lived from nineteen twenty eight to twenty fifteen. "
      "You might know his story from the movie A Beautiful Mind.",
      T("Nash equilibrium"),
      W("John Nash  (1928 - 2015)", id="jn", x=960, y=220, size=60, align="center", color=GRAY),
      W("American mathematician", x=960, y=300, size=44, align="center", color=GRAY)),
    S("A Nash equilibrium is the result of all players playing their best strategy, given what their competitors are doing.",
      W("Nash equilibrium = everyone plays their BEST strategy", id="d", x=140, y=420, size=56, color=BLUE),
      W("given what the competitors are doing", id="d2", x=420, y=500, size=56, color=BLUE),
      U("d/BEST", RED)),
    S("In other words, once you see what everyone else did, nobody wants to change their move. No regrets.",
      W("-> nobody wants to switch.  No regrets!", id="nr", x=140, y=620, size=54, color=RED), HL("nr/No regrets!")),
    S("Here's a trick to find it. For each player, underline their best response to every move of the other player. Any cell where both payoffs are underlined is a Nash equilibrium.",
      W("TRICK:", id="tr", x=140, y=760, size=60, color=ORANGE, font="bold"),
      W("underline each player's best responses", id="t1", x=360, y=760, size=52),
      W("both underlined in a cell  =  Nash equilibrium!", id="t2", x=360, y=850, size=52),
      U("t1/underline", ORANGE), C("t2/Nash equilibrium!", GREEN, at=0.8)),
)

# 25 ─ NE 2x2
scene(
    S("Let's try it. Player one picks Up or Down. Player two picks Left or Right. The red numbers are player one's payoffs, the blue ones are player two's.",
      T("Finding a Nash equilibrium"),
      M("m", 700, 330, 300, 160, ["Up", "Down"], ["Left", "Right"],
        [[("1", "3"), ("3", "2")], [("2", "0"), ("0", "-1")]], "Player 1", "Player 2", style="pair", fs=64)),
    S("If player two plays Left, player one compares one and two. Two is better, so underline it. If player two plays Right, three beats zero, so underline three.",
      U("m.r1c0.a", RED, at=0.35), U("m.r0c1.a", RED, at=0.8)),
    S("Now player two. If player one plays Up, three beats two: underline. If player one plays Down, zero beats minus one: underline zero.",
      U("m.r0c0.b", BLUE, at=0.35), U("m.r1c0.b", BLUE, at=0.8)),
    S("Which cell has both numbers underlined? Down, Left. That's our Nash equilibrium. From there, neither player wants to switch.",
      C("m.r1c0", GREEN, pad=6, at=0.25),
      W("NE:  (Down, Left)", id="ne", x=1450, y=650, size=64, color=GREEN, font="bold", align="center", at=0.45), K("ne", GREEN)),
)

# 26 ─ Two NE
scene(
    S("Games can have more than one Nash equilibrium. In this one, both players do better when they pick the same option.",
      T("More than one Nash equilibrium"),
      M("m", 700, 320, 280, 150, ["I", "A"], ["I", "A"],
        [[("2", "1"), ("0", "0")], [("0", "0"), ("1", "2")]], "Player 1", "Player 2", style="pair", fs=64)),
    S("Underline the best responses: two and one in the top left, one and two in the bottom right. So both I, I and A, A are Nash equilibria.",
      U("m.r0c0.a", RED, at=0.15), U("m.r1c1.a", RED, at=0.3), U("m.r0c0.b", BLUE, at=0.45), U("m.r1c1.b", BLUE, at=0.55),
      C("m.r0c0", GREEN, pad=6, at=0.7), C("m.r1c1", GREEN, pad=6, at=0.85)),
    S("Think of two friends choosing where to meet. One prefers the cinema, the other prefers a cafe, but both would rather be together than alone. "
      "Either meeting point is stable. Which one actually happens? Game theory alone can't tell you.",
      W("Friends meeting up:  cinema or cafe?", id="f", x=140, y=720, size=54, color=PURPLE),
      W("both choices are stable, but which one happens?", id="f2", x=200, y=810, size=50, color=GRAY)),
)

# 27 ─ Price game 3x3
scene(
    S("Now an oligopoly pricing game. Firms A and B each choose a price: ten, twenty, or thirty euros. The payoffs are profits, in millions of euros.",
      T("Price competition game"),
      W("(profits in EUR million)", x=1480, y=820, size=44, color=GRAY),
      M("m", 470, 300, 300, 150, ["P = 10", "P = 20", "P = 30"], ["P = 10", "P = 20", "P = 30"],
        [[("0", "0"), ("6", "-2"), ("5", "-3")],
         [("-2", "6"), ("3", "3"), ("10", "2")],
         [("-3", "5"), ("2", "10"), ("6", "6")]], "Firm A", "Firm B", c1=RED, c2=BLUE, style="diag", fs=50)),
    S("Firm A's best responses: if B charges ten, A's best is ten. If B charges twenty, A still picks ten and earns six. If B charges thirty, A picks twenty and earns ten.",
      U("m.r0c0.a", RED, at=0.25), U("m.r0c1.a", RED, at=0.55), U("m.r1c2.a", RED, at=0.85)),
    S("Firm B is symmetric: ten against ten, ten against twenty, and twenty against thirty.",
      U("m.r0c0.b", BLUE, at=0.2), U("m.r1c0.b", BLUE, at=0.45), U("m.r2c1.b", BLUE, at=0.75)),
    S("Only one cell has both underlined: ten, ten. Both firms charge ten euros, and both earn zero profit.",
      C("m.r0c0", GREEN, pad=6, at=0.3)),
    S("But look! If they both charged thirty, each would earn six million. Price competition drives prices all the way down. Great for customers, painful for the firms.",
      C("m.r2c2", ORANGE, pad=6, at=0.15),
      W("price war ->", id="pw", x=1440, y=430, size=50, color=RED),
      W("prices driven", x=1440, y=490, size=50, color=RED),
      W("DOWN!", id="dn", x=1440, y=550, size=60, color=RED, font="bold")),
)

# 28 ─ No NE
scene(
    S("Let's use the underline trick on a bigger game. Here, player one's best responses are: Down against Left, Middle against Center, and Down against Right.",
      T("A game with NO Nash equilibrium"),
      M("m", 640, 310, 250, 140, ["Up", "Middle", "Down"], ["Left", "Center", "Right"],
        [[("1", "3"), ("2", "1"), ("1", "2")],
         [("2", "1"), ("3", "2"), ("1", "4")],
         [("3", "2"), ("1", "3"), ("2", "2")]], "Player 1", "Player 2", style="pair", fs=56),
      U("m.r2c0.a", RED, at=0.55), U("m.r1c1.a", RED, at=0.75), U("m.r2c2.a", RED, at=0.92)),
    S("Player two's best responses: Left against Up, Right against Middle, and Center against Down.",
      U("m.r0c0.b", BLUE, at=0.3), U("m.r1c2.b", BLUE, at=0.55), U("m.r2c1.b", BLUE, at=0.8)),
    S("Any cell with both underlined? Nope. Not a single one. So there's no Nash equilibrium here. Players always want to switch, kind of like rock, paper, scissors.",
      W("No NE!", id="no", x=1640, y=500, size=80, color=RED, font="bold", align="center", at=0.3),
      W("(like rock-", x=1640, y=620, size=44, color=GRAY, align="center"),
      W("paper-scissors)", x=1640, y=670, size=44, color=GRAY, align="center")),
)

# 29 ─ Two NE, then overwrite
scene(
    S("Next game. Player one's best responses: Middle against Left, Down against Center, and Middle against Right.",
      T("Change one row, change everything"),
      M("m", 560, 300, 250, 150, ["Up", "Middle", "Down"], ["Left", "Center", "Right"],
        [[("1", "1"), ("2", "1"), ("1", "2")],
         [("3", "1"), ("3", "2"), ("2", "4")],
         [("2", "2"), ("4", "3"), ("1", "1")]], "Player 1", "Player 2", style="pair", fs=54, ty=0.36),
      U("m.r1c0.a", RED, at=0.5), U("m.r2c1.a", RED, at=0.72), U("m.r1c2.a", RED, at=0.92)),
    S("Player two: Right against Up, Right against Middle, and Center against Down.",
      U("m.r0c2.b", BLUE, at=0.3), U("m.r1c2.b", BLUE, at=0.55), U("m.r2c1.b", BLUE, at=0.8)),
    S("Two cells with both underlined: Middle, Right, and Down, Center. So this game has two Nash equilibria.",
      C("m.r1c2", GREEN, pad=4, at=0.3), C("m.r2c1", GREEN, pad=4, at=0.55),
      W("2 NE!", id="two", x=1600, y=420, size=70, color=GREEN, font="bold", align="center", at=0.8)),
    S("Now watch what happens if I change just the Down row. Let me cross these out. Two, three. One, two. One, one.",
      X("m.r2c0", RED, at=0.2), W("(2, 3)", id="n0", x=685, y=700, size=44, color=GREEN, align="center"),
      X("m.r2c1", RED), W("(1, 2)", id="n1", x=935, y=700, size=44, color=GREEN, align="center"),
      X("m.r2c2", RED), W("(1, 1)", id="n2", x=1185, y=700, size=44, color=GREEN, align="center"),
      X("two", RED)),
    S("Now Middle is player one's best response no matter what. It's a dominant strategy! And player two still answers Middle with Right. "
      "So the only Nash equilibrium left is Middle, Right.",
      U("m.r1c1.a", RED, at=0.1),
      C("m.r1c2", GREEN, pad=12, at=0.55),
      W("Only NE:", id="o1", x=1600, y=520, size=56, color=GREEN, align="center", at=0.7),
      W("(Middle, Right)", id="o2", x=1600, y=590, size=56, color=GREEN, font="bold", align="center")),
)

# 30 ─ Price leadership
scene(
    S("Back to other oligopoly models. In the price leadership model, one dominant firm sets the price, and all the smaller firms follow it.",
      T("Price leadership"),
      W("LEADER", id="ld", x=960, y=240, size=80, font="bold", color=BLUE, align="center"), BX("ld", BLUE, pad=20),
      A((880, 360), (480, 520), BLUE), A((960, 360), (960, 520), BLUE), A((1040, 360), (1440, 520), BLUE),
      W("follower", id="f1", x=480, y=530, size=48, align="center"),
      W("follower", id="f2", x=960, y=530, size=48, align="center"),
      W("follower", id="f3", x=1440, y=530, size=48, align="center"),
      W("<- sets the price", x=1180, y=262, size=44, color=GRAY)),
    S("The leader picks the price that maximizes its own profit, knowing the smaller firms will then produce their profit-maximizing quantity at that price. "
      "The followers go along, even though it's not their own ideal price.",
      W("Leader: max own profit, knowing followers produce their best Q at that P", id="l1", x=120, y=660, size=46),
      W("Followers: accept P, even if it's not their ideal price", id="l2", x=120, y=740, size=46)),
    S("But there's a dark side. A leader can also cut prices so low that it drives smaller rivals out of the market. Not to maximize profit, but to kill competition. "
      "That's called predatory pricing, and it's illegal.",
      W("Predatory pricing:  price super low to kill rivals", id="pp", x=120, y=850, size=54, color=RED),
      W("ILLEGAL", id="il", x="after:pp", size=60, color=RED, font="bold"), BX("il", RED)),
)

# 31 ─ Cournot
scene(
    S("The Cournot model, pronounced Coor-noh, goes back to the nineteenth century, to the mathematician Antoine Augustin Coor-noh.",
      T("The Cournot model"),
      W("Antoine Augustin Cournot  (19th century)", id="c", x=960, y=220, size=50, color=GRAY, align="center")),
    S("Picture a duopoly. Two firms, identical products, no collusion. Each firm expects the other to produce some quantity, and picks its own best quantity given that. "
      "When both firms are best-responding to each other, we reach a Nash equilibrium.",
      W("Duopoly, identical products, NO collusion", id="d1", x=140, y=320, size=52),
      W("each picks its best Q, given the rival's Q  ->  Nash equilibrium", id="d2", x=140, y=400, size=52),
      U("d2/Nash equilibrium", GREEN)),
    S("The key result: total output is more than a monopoly would produce, but less than under perfect competition.",
      L([[(200, 600), (1720, 600)]], INK, 6), L([[(1700, 580), (1725, 600), (1700, 620)]], INK, 6),
      W("total Q", x=1650, y=630, size=40, color=GRAY),
      L([[(420, 585), (420, 615)], [(900, 585), (900, 615)], [(1450, 585), (1450, 615)]], INK, 6),
      W("Monopoly", x=420, y=520, size=48, color=RED, align="center"),
      W("Cournot", id="cq", x=900, y=520, size=48, color=PURPLE, align="center"),
      W("Perfect comp.", x=1450, y=520, size=48, color=GREEN, align="center")),
    S("Quick example: say demand is P equals one hundred minus Q, and marginal cost is ten. A monopoly produces forty five units and charges fifty five. "
      "Two Cournot firms produce thirty each: sixty in total, at a price of forty. And perfect competition gives ninety units at a price of ten.",
      W("P = 100 - Q,   MC = 10", id="dm", x=960, y=700, size=52, color=BLUE, align="center"),
      W("Q = 45, P = 55", x=420, y=780, size=44, color=RED, align="center", at=0.3),
      W("Q = 30 + 30 = 60, P = 40", x=900, y=780, size=44, color=PURPLE, align="center", at=0.55),
      W("Q = 90, P = 10", x=1450, y=780, size=44, color=GREEN, align="center", at=0.85)),
    S("And as more firms join the oligopoly, total output keeps rising and the price keeps falling, closer and closer to the competitive outcome.",
      W("more firms  ->  Q goes up, P goes down  ->  closer to competition", id="mf", x=960, y=900, size=52, color=ORANGE, align="center"),
      A((960, 640), (1280, 640), ORANGE, at=0.6)),
)

# 32 ─ Contestable markets
scene(
    S("Contestable markets are markets where entry and exit are easy enough to hold prices at a competitive level, even if no new firm actually enters.",
      T("Contestable markets"),
      W("Easy entry & exit  ->  prices stay competitive", id="d", y=220, size=58, color=BLUE),
      W("...even if nobody actually enters!", id="d2", x=200, size=52, color=GRAY), U("d2/nobody", RED)),
    S("The threat alone is enough. If the firms already in the market raise prices, a newcomer could jump in and steal those profits.",
      W("the THREAT of competition keeps prices low", id="th", y=440, size=56, color=RED), HL("th/THREAT")),
    S("And this is another weakness of concentration ratios: they don't tell you how contestable a market is. "
      "A route might be served by just one airline, with a sky-high concentration ratio, yet prices stay low, "
      "because a low-cost airline could move a plane onto that route tomorrow.",
      W("CR doesn't show contestability!", id="cr", y=560, size=54, color=PURPLE),
      W("Istanbul", id="ist", x=300, y=760, size=56), W("Izmir", id="izm", x=1400, y=760, size=56),
      L([[(560, 790), (1380, 790)]], INK, 4),
      W("1 airline: CR = 100%...", x=700, y=700, size=44, color=GRAY, at=0.5),
      W("...but a low-cost airline could enter tomorrow!", id="lc", x=480, y=840, size=48, color=GREEN, at=0.75)),
)

# 33 ─ Good or bad
scene(
    S("So, is oligopoly good or bad for the economy? Let's split the board.",
      T("Oligopoly: good or bad?"),
      L([[(960, 210), (960, 980)]], GRAY, 4),
      W("BAD", id="bad", x=520, y=210, size=70, color=RED, font="bold", align="center"),
      W("GOOD", id="good", x=1400, y=210, size=70, color=GREEN, font="bold", align="center")),
    S("On the negative side: except for models like contestable markets, oligopoly models usually predict that concentration leads to prices above marginal cost, "
      "and output below the allocatively efficient level.",
      W("Price above MC", id="b1", x=110, y=360, size=54),
      W("Output below the", x=110, y=460, size=54),
      W("efficient level", id="b2", x=110, y=530, size=54),
      U("b1/above MC", RED, at=0.75)),
    S("On the positive side: if there are economies of scale, a few big firms may produce more cheaply than many small ones, and that can even mean lower prices.",
      W("Economies of scale", id="g1", x=1010, y=360, size=54),
      W("-> lower costs, maybe", x=1010, y=430, size=46, color=GRAY),
      W("lower prices", x=1060, y=485, size=46, color=GRAY)),
    S("And when products aren't identical, competition among oligopolists can bring variety and innovation. Big firms can afford to innovate. Think of the smartphone race between Apple and Samsung.",
      W("Variety & innovation", id="g2", x=1010, y=600, size=54),
      W("(they can afford R&D)", x=1010, y=685, size=46, color=GRAY),
      W("e.g. Apple vs Samsung", id="g3", x=1010, y=760, size=50, color=PURPLE), U("g2", GREEN)),
)

# 34 ─ Concentration & innovation
scene(
    S("This leads to a big debate. Technological progress is one of the main sources of economic growth throughout history. So which market structure is best for innovation?",
      T("Does concentration boost innovation?"),
      W("Tech progress = a major source of growth", id="a", y=215, size=54, color=GRAY)),
    S("Economists Joseph Shoom-payter and John Kenneth Gal-brayth argued, in works now considered classics, that industrial concentration actually increases the rate of technological advance.",
      W("Schumpeter & Galbraith:  YES!", id="sg", y=320, size=64, color=BLUE, font="bold"),
      W("concentration speeds up innovation", id="sg2", x=200, size=54, color=BLUE)),
    S("Their evidence: firms in highly concentrated industries spend more on research and development, as a percentage of sales, than firms in less concentrated industries.",
      W("1)  concentrated industries spend more on R&D (% of sales)", id="e1", x=140, y=560, size=48)),
    S("Plus, a perfectly competitive firm doesn't earn enough profit to do much R and D. In the long run it earns zero economic profit, so if an experiment fails, it could be driven out of the market.",
      W("2)  competitive firms: zero profit -> can't afford failed experiments", id="e2", x=140, y=660, size=48)),
    S("And even if a competitive firm does innovate, its rivals copy it so fast that the reward disappears.",
      W("3)  if they innovate, rivals copy it fast -> reward wiped out", id="e3", x=140, y=760, size=48),
      U("e3/reward wiped out", RED)),
)

# 35 ─ Marshall
scene(
    S("The opposing view says large firms that aren't threatened by competition get lazy. Sluggish performance, slow growth.",
      T("The other side: competition wins"),
      W("Big firms with no rivals  ->  lazy, sluggish, slow growth", id="a", y=220, size=52, color=RED)),
    S("Alfred Marshall, back in eighteen ninety, agreed that big firms have a great advantage in making expensive experiments. "
      "But he argued that in the long run, this counts for little compared with the inventive force of a multitude of small entrepreneurs.",
      W("Alfred Marshall (1890):", id="m", y=340, size=58, color=BLUE, font="bold"),
      W("big firms can afford expensive experiments, BUT...", id="m2", x=200, size=50),
      W("many small inventors win in the long run!", id="m3", x=200, size=54, color=BLUE), HL("m3")),
    S("In other words, inventiveness and firm size go in opposite directions.",
      W("inventiveness  vs  firm size:  opposite directions", id="inv", x=140, y=650, size=50, color=PURPLE)),
    S("And history partly backs him up. The high tech revolution grew out of tiny startups. Apple, Cisco, and even Microsoft barely existed a generation earlier. "
      "And many biotech firms started from research by individual scientists in university labs.",
      W("Apple, Cisco, Microsoft: all started tiny", id="st", x=140, y=760, size=52, color=GREEN),
      W("biotech: born in university labs", id="bt", x=140, y=850, size=52, color=GREEN)),
    S("So the honest answer? Both sides have a point. And economists still debate it today.",
      W("still debated today!", id="deb", x=1500, y=920, size=56, color=ORANGE, align="center"), C("deb", ORANGE)),
)

# 36 ─ Recap
scene(
    S("Alright, let's recap the whole chapter.",
      T("Recap: Chapter 14")),
    S("Oligopoly: a few firms, interdependence, and strategic behavior.",
      W("Oligopoly = few firms + interdependence + strategy", id="r1", x=200, y=220, size=50), K("r1", GREEN)),
    S("We measure concentration with the concentration ratio and the H H I. Above eighteen hundred means highly concentrated.",
      W("Concentration: CR(n) and HHI  (HHI > 1,800 = high)", id="r2", x=200, y=320, size=50), K("r2", GREEN)),
    S("Game theory: dominant strategies, the prisoners' dilemma, maxi-min, and Nash equilibrium with the underline trick.",
      W("Game theory: dominant strategy, prisoners' dilemma,", id="r3", x=200, y=420, size=50),
      W("maximin, Nash equilibrium (underline trick!)", x=260, y=485, size=50), K("r3", GREEN)),
    S("Cartels like Oh-peck try to act like a monopoly, but every member is tempted to cheat.",
      W("Cartels (OPEC) act like a monopoly, but members cheat", id="r4", x=200, y=585, size=50), K("r4", GREEN)),
    S("Other models: price leadership, Cournot, and contestable markets.",
      W("Price leadership, Cournot, contestable markets", id="r5", x=200, y=685, size=50), K("r5", GREEN)),
    S("And the big trade-off: higher prices, but possibly more innovation.",
      W("Trade-off: higher prices vs. more innovation?", id="r6", x=200, y=785, size=50), K("r6", GREEN)),
    S("If you can find a Nash equilibrium with the underline trick, and compute an H H I without messing up the arithmetic, unlike me earlier, you're in great shape. Good luck!",
      W("Good luck!", id="gl", x=960, y=900, size=90, font="bold", color=RED, align="center"), U("gl", RED, double=True)),
)
