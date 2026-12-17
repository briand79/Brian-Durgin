# Bitcoin — Project Research Brief

**Prepared for Brian, 28 November 2026.** Groundwork for a project whose final shape (film or written) is not yet chosen. This brief is research, not a script.

**Framing rule:** neutral and evidence-first. On every contested point the strongest major perspectives are presented and attributed to those who hold them. Where authoritative data settles a factual question, the data leads. Nothing here is investment advice, and nothing here recommends buying or selling anything.

**A note on dates.** Bitcoin figures move daily. Every volatile figure below carries its date and source. Prices cited: Bitcoin traded near **$59,700–$60,000 on 28 November 2026**, down from a record close near **$124,800 on 6 October 2025** (all-time intraday high about $126,000) — a drawdown of roughly 53 per cent from the peak (Bitstamp daily closes, cross-checked across exchanges).

---

## 1. What Bitcoin Is

### 1.1 Protocol basics

Bitcoin is a peer-to-peer electronic cash system proposed in Satoshi Nakamoto's 2008 whitepaper, *Bitcoin: A Peer-to-Peer Electronic Cash System*, and launched on 3 January 2009. Its defining features:

- **Fixed supply.** The protocol caps total issuance at 21 million BTC. As of late November 2026 about 19.9–20.1 million have been issued (roughly 95–96 per cent of the eventual total; sources differ slightly by series).
- **Issuance and halvings.** New coins enter circulation only as the block subsidy paid to miners. The subsidy halves every 210,000 blocks (roughly four years): 50 BTC at launch (2009), then 25 (28 Nov 2012), 12.5 (9 Jul 2016), 6.25 (11 May 2020) and **3.125 BTC since block 840,000 on 20 April 2024** — the current, fifth era. New issuance is about **450 BTC per day**. The **next halving is expected around April 2028** at block 1,050,000, cutting the subsidy to 1.5625 BTC; the date is an estimate because halvings are triggered by block height, not the calendar. Issuance ends around 2140, after which miners are paid from transaction fees alone. (bitcoin.org halving tracker; block-height data, November 2026.)
- **Proof of work.** Transactions are batched into blocks roughly every ten minutes. Miners compete to find a valid block by performing SHA-256 hash computations; the difficulty of that target adjusts every 2,016 blocks (about two weeks) to hold the ten-minute pace.
- **Decentralised validation.** Anyone can run a node that independently verifies every rule — supply, signatures, no double-spending. Miners propose blocks; nodes decide whether to accept them. No company, foundation or government operates the network.
- **Custody and keys.** Ownership is control of private keys. Coins can be held by their owner (self-custody, with full responsibility: lost keys mean lost coins, irreversibly) or by a custodian such as an exchange or an ETF provider (convenient, but the holder then carries counterparty risk — the 2022 collapse of the FTX exchange is the standard example critics and supporters both cite).

### 1.2 The bull case, as its proponents state it

- **Digital scarcity.** Proponents argue that a credibly fixed supply of 21 million, enforced by thousands of independent nodes rather than by an issuer's promise, makes Bitcoin the first absolutely scarce digital asset — "digital gold." Unlike gold, they note, the supply schedule is known in advance and cannot respond to price.
- **Censorship resistance and portability.** Because no intermediary is required, proponents say Bitcoin can be held and transferred by people whose banking access is restricted, frozen or debased, and that this is a real use in countries with capital controls or high inflation, not only a speculation.
- **Institutional adoption.** The US Securities and Exchange Commission approved spot Bitcoin exchange-traded funds on 10 January 2024; eleven launched the next day, led by BlackRock's iShares Bitcoin Trust (IBIT) and Fidelity's FBTC. The ETFs took in about $35.2 billion of net inflows in 2024 and $21.4 billion in 2025 (SoSoValue). Corporate treasuries followed the model set by Strategy (formerly MicroStrategy), which held **851,305 BTC as of 22 November 2026** (its Form 8-K filings) — about 4 per cent of all Bitcoin that will ever exist; roughly 170 listed companies held about 1.29 million BTC in total (treasury trackers compiling company filings, 28 November 2026).
- **Maturing volatility.** Supporters point out that annualised volatility has fallen over time — from well over 100 per cent in Bitcoin's early years to roughly 23–35 per cent in 2024–2025 readings — and argue each cycle's drawdowns have grown shallower (−94%, −86%, −84%, −78%, and about −53% so far in the current cycle).

### 1.3 The sceptic case, as its critics state it

- **The drawdown record.** Critics answer the maturity argument with the same table: Bitcoin has fallen more than 50 per cent from a high at least seven times since 2011, including −83 per cent (2017–18) and −77 per cent (Nov 2021–Nov 2022), and about −53 per cent from the October 2025 peak to June/November 2026 (Bitstamp closes). An asset that can halve is, critics argue, not functioning as a stable store of value over the horizons most savers care about.
- **Crisis behaviour versus the hedge claim.** In the March 2020 COVID crash Bitcoin fell roughly 50 per cent in days, alongside equities, and in 2022 it fell with technology stocks as interest rates rose. Analyses of monthly returns find a positive correlation with the S&P 500 (about +0.3 over 2017–2026 in one calculation) and that Bitcoin fell in most months when equities fell sharply. Critics conclude it has behaved as a high-volatility risk asset in crises, not as the hedge its advocates describe; supporters counter that over full cycles, and against currency debasement rather than against equity drawdowns, the record looks different.
- **Payments adoption limits.** Base-layer throughput is about seven transactions per second, fees spike under congestion, and after seventeen years Bitcoin remains a minor medium of exchange: no country now mandates its acceptance (see Section 3), and most holders hold it as an asset rather than spend it. Critics argue this undercuts the original "electronic cash" purpose; proponents answer with the Lightning Network and with the store-of-value-first framing.
- **No cash flows.** Critics note Bitcoin produces no earnings, rent or coupon, so its price rests entirely on what a later buyer will pay — the foundation of the Ponzi-style argument examined in Section 5.

---

## 1A. The Other "Bitcoins"

Several different assets trade under the Bitcoin name, and this brief had not covered them. There is one original chain, a family of hard forks — splits in which a copy of the ledger went its own way, with holders of the original receiving an equal balance on the new chain — and one large token that is not a chain at all but a claim on Bitcoin held by a custodian. All prices and market capitalisations are as of 28 November 2026 (CoinGecko and CoinMarketCap listings) unless stated otherwise.

### 1A.1 The original, for scale

Bitcoin itself (BTC): about $59,700–$60,000, market capitalisation about $1.2 trillion (see Section 6). Everything below is small beside it: all the named forks combined come to roughly $4.6 billion, under 0.4 per cent of Bitcoin's value.

### 1A.2 The forks that carry the name

- **Bitcoin Cash (BCH).** Split from Bitcoin on 1 August 2017 in the block-size dispute: where Bitcoin's majority adopted SegWit and kept small blocks, BCH raised the block size (to 8 MB, later 32 MB) to pursue the "electronic cash" use directly. About $207, market capitalisation about $4.2 billion (ranked around 22nd among crypto assets). It is by far the largest surviving fork, still listed on major exchanges — but one BCH is worth about 0.35 per cent of one BTC.
- **Bitcoin SV (BSV).** Split from Bitcoin Cash on 15 November 2018, in a further dispute over block size and protocol changes. "SV" stands for "Satoshi Vision"; its leading promoters were Craig Wright and Calvin Ayre, and Wright publicly claimed to be Satoshi Nakamoto himself. About $14.30, market capitalisation about $287 million. Its standing has narrowed steadily: Binance delisted it in 2019 and Coinbase completed a delisting in January 2024, and it is no longer tradable on several major platforms.
- **Bitcoin Gold (BTG).** Forked at block 491,407 on 24 October 2017 (launched the following month). Its change was to the mining algorithm — Equihash instead of SHA-256 — so that ordinary graphics cards, rather than specialised ASICs, could mine it. About $0.30, market capitalisation about $5.5 million, with negligible daily trading volume: effectively dormant. Its small network also suffered majority ("51 per cent") attacks in May 2018 and January 2020, in which attackers reversed transactions.
- **Bitcoin Diamond (BCD).** Forked in November 2017 with a tenfold larger eventual supply. About $0.045, market capitalisation about $8.5 million (CoinMarketCap, 25–27 November 2026), with near-zero daily volume.
- **eCash (XEC).** A grandchild rather than a child: it descends from Bitcoin Cash through the November 2020 split on the Bitcoin ABC side of that fork, rebranded as eCash in 2021 and no longer trading under the Bitcoin name. Market capitalisation about $105 million.

### 1A.3 Wrapped Bitcoin (WBTC) — not a fork

Wrapped Bitcoin, launched in January 2019, is an ERC-20 token on the Ethereum network. Each WBTC is meant to be backed one-for-one by a real bitcoin held by a custodian (originally and principally BitGo), and tokens are created and destroyed through authorised merchants as bitcoin moves into and out of custody. About 117,000 WBTC were in circulation, a market capitalisation of about $7.1 billion (CoinGecko, 26–28 November 2026) — larger than every fork combined. The difference matters: a fork is its own chain, with its own miners, rules and risks, and holding BCH or BSV means holding a different asset. Holding WBTC means holding a claim on Bitcoin with a company in the middle — its value depends on the custodian actually holding the coins and honouring redemption. That dependence became news in 2024, when BitGo's plan to move custody into a joint venture with BiT Global, a firm associated with Justin Sun, drew public concern from parts of the market, and some lending protocols moved to reduce their WBTC exposure.

### 1A.4 The naming hazard

Only one asset is the original chain, but the shared name has repeatedly been used to present a fork as "the real Bitcoin." Bitcoin Cash's best-known promoter, Roger Ver, campaigned on exactly that claim through Bitcoin.com, and the site drew documented complaints in 2017–18 that its labelling led newcomers to buy BCH believing they were buying Bitcoin. Bitcoin SV's promoter went further, claiming to be Bitcoin's inventor; in March 2024 the UK High Court ruled in *COPA v Wright* that Craig Wright is not Satoshi Nakamoto. The practical test for a buyer is the ticker, not the name: BTC is the original; every other "Bitcoin" is a fork, a claim, or a marketing exercise.

---

## 1B. Privacy: What a Bitcoin Transaction Remembers

Brian's question: does Bitcoin hold your information when you make a transaction? The short answer is that the network keeps a permanent, public record of every transaction ever made — but the record itself contains no names. Whether that record becomes *your* information depends on whether an address in it can be tied to you, and that tie is usually made off-chain, at the edges of the system.

### 1B.1 The ledger itself: everything about the money, nothing about the person

Every confirmed transaction is recorded in the blockchain: the addresses the funds came from and went to, the amounts, the fee paid, and the block — and therefore approximately the time — in which it was included. Because each block commits cryptographically to all the history before it, and because thousands of independently run full nodes each keep a complete copy, the record is effectively permanent: it cannot be edited or deleted after the fact, and anyone can download the whole of it and re-analyse it, including with tools that did not exist when a transaction was made. What the ledger does not contain is identity. The protocol has no field for a name, an account holder or a purpose; an address is a string derived from a public key, and the chain records movements between strings.

### 1B.2 Pseudonymity, not anonymity — and the industry that links the strings

Bitcoin's privacy model is pseudonymity, not anonymity: the strings are consistent identifiers, and consistent identifiers accumulate linkable history. A commercial analysis industry — Chainalysis, Elliptic and TRM Labs are the largest firms — exists to reconstruct that history for exchanges, banks and governments. In the firms' own published descriptions, the work has two distinct layers:

- **Clustering.** Heuristics group addresses that are probably controlled by one entity. The foundational one is common-input ownership: when several addresses are spent together as inputs to a single transaction, one party must have held all the keys, so those addresses are treated as one wallet. Change-address detection adds the address that receives the spender's own change, and address reuse welds an address's separate transactions into a single profile. Chainalysis itself is explicit that clustering is structural evidence with known failure modes — a CoinJoin transaction, for instance, is deliberately built to break the co-spend assumption.
- **Attribution.** A cluster becomes a name only with off-chain information: an exchange's customer records, a seizure, a merchant's invoice, an address its owner posted publicly. The firms maintain labelled databases of clusters attributed to exchanges, services and criminal enterprises, and sell tracing tools that follow funds through the graph hop by hop.

That this works in practice, and not only in sales material, is a matter of court record. In the Bitfinex case, 119,754 BTC were stolen from the exchange in August 2016. According to the Department of Justice, about 25,000 of the coins were moved out over the following five years through a laundering process that ended with funds in financial accounts controlled by Ilya Lichtenstein and Heather Morgan; agents traced the flows on the public ledger — the DOJ's announcement put it as following "the money through the blockchain" — and, executing search warrants on the couple's online accounts, recovered the wallet's private keys from files in Lichtenstein's cloud storage. In February 2022 the government seized more than 94,000 BTC, then worth over $3.6 billion and at that time the largest financial seizure in DOJ history. Both defendants pleaded guilty in August 2023; in November 2024 Lichtenstein was sentenced to five years in prison and Morgan to eighteen months, and later forfeiture filings put total recoveries connected to the theft at roughly $10 billion. Two honest qualifications belong with the case: no cryptography was broken — the trail was structural, and the keys came from the suspects' own files — and the stolen coins were unusually visible, because the whole market knew which addresses to watch from the day of the hack.

### 1B.3 Where identity attaches

In ordinary use, identity attaches at the edges, where Bitcoin meets the regulated financial system:

- **Exchanges and brokers.** A regulated exchange must identify its customers — government identity documents, address, tax identification number — under anti-money-laundering law (in the US, the Bank Secrecy Act regime administered by FinCEN; in the EU, the anti-money-laundering directives alongside MiCA licensing). The exchange therefore knows which named person owns the account that deposited from, or withdrew to, a given address. One attributed address can expose the entire cluster it belongs to, and with it that wallet's whole history.
- **Tax reporting.** In the US, custodial brokers now report customers' digital-asset sales to the IRS on **Form 1099-DA**, under regulations finalised in July 2024 (T.D. 10000): gross proceeds for sales made in 2025 (the first forms were issued in early 2026), and cost basis as well for sales from 2026 onward — basis only for "covered" assets bought at that same broker on or after 1 January 2026 and held there until sold. The companion rule that would have treated decentralised-finance front-ends as brokers was repealed by Congress under the Congressional Review Act, signed into law on 10 April 2025 (Public Law 119-5), so the reporting net covers custodial brokers, not non-custodial software.

### 1B.4 The two-sided summary

- **Against cash.** A physical cash payment leaves no central record at all; a Bitcoin payment leaves a permanent, public one. Privacy researchers make the further point that the record is retroactively analysable: a transaction that looks unidentifiable today can be identified years later, when some address in its cluster touches an identified service. Cash has traces of its own — cameras, serial numbers, official reports on large cash transactions — but no global, permanent, searchable ledger.
- **Against bank money.** A bank transfer is the opposite configuration: the record names the parties, but it is private to the institutions and the state, and the institution can freeze or reverse the payment. Bitcoin's record names nobody and can be read by everybody, and nobody can reverse it. Which arrangement is "more private" depends on whom you want privacy from — a point each side of the argument makes, in opposite directions.
- **Privacy tools exist, and their legal position is unsettled rather than simply illegal.** CoinJoin constructions combine many users' inputs into a single transaction to defeat the co-spend heuristic; mixers pool funds and pay them out to fresh addresses; the Lightning Network settles most payments off-chain, so individual payments never appear on the public ledger (only the opening and closing of a payment channel do). Using such tools is not, in itself, an offence in any jurisdiction this brief covers. Operating them as a business is where prosecutions have landed in the US, on an unlicensed-money-transmission theory. Samourai Wallet's founders pleaded guilty in July 2025 to conspiracy to operate an unlicensed money transmitting business — not to money laundering — and were sentenced in November 2025 to five years (Keonne Rodriguez, the statutory maximum) and four years (William Lonergan Hill); the defence had disclosed that FinCEN advised prosecutors before the charges that Samourai's non-custodial software was not money transmission, and the prosecution proceeded on its own theory anyway. Tornado Cash, an Ethereum mixer, shows the sanctions side moving the other way: OFAC sanctioned it in August 2022, the Fifth Circuit held in *Van Loon v. Department of the Treasury* (26 November 2024) that its immutable smart contracts are not "property" the sanctions statute can reach, and the Treasury removed it from the sanctions list on 21 March 2025 — while co-founder Roman Semenov remains sanctioned as an individual, and developer Roman Storm was convicted in August 2025 on the unlicensed-transmission conspiracy count only, the jury deadlocking on the money-laundering and sanctions counts; his retrial on those counts is scheduled for 26 April 2027, his motion for acquittal is undecided, and he has not been sentenced (status as reported to November 2026). The honest summary: the code was delisted, the people are still being prosecuted, and the line between writing privacy software and running a money business is currently being drawn case by case.

---

## 2. Energy and Environment

### 2.1 How much electricity

The most widely cited academic source is the Cambridge Centre for Alternative Finance (CCAF). Its **April 2025 Digital Mining Industry Report** estimated network electricity consumption at about **138 terawatt-hours per year — roughly 0.5 per cent of global electricity** — with network emissions of about **39.8 million tonnes of CO₂ equivalent**. Cambridge's live index (CBECI), which models consumption from hashrate and hardware efficiency, has annualised higher since — secondary compilations put the live best-guess in the **170–180 TWh range by late 2025 into 2026** as hashrate grew after the 2024 halving. All such figures are model outputs with wide bounds, not meter readings; Cambridge itself stresses that changing its electricity-price assumption "can substantially change the model output."

### 2.2 The energy mix, and the dispute over it

Cambridge's 2025 industry survey (covering firms representing about 48 per cent of global mining activity, self-reported) found:

- **Sustainable sources: 52.4 per cent** (renewables 42.6 per cent — hydro 23.4, wind 15.4, solar 3.2 — plus nuclear 9.8), up from 37.6 per cent in its 2022 estimate.
- **Natural gas: 38.2 per cent** — now the largest single source, up from 25.0 per cent.
- **Coal: 8.9 per cent**, down sharply from 36.6 per cent in 2022.

The dispute: industry advocates cite the 52.4 per cent figure as evidence mining is majority low-carbon and cleaner than the wider data-centre sector. Critics (including the Digiconomist project) reply that the survey is self-reported by firms that chose to answer, that natural gas is still a fossil fuel and the largest single source, and that absolute consumption keeps rising with hashrate even as the mix improves. Both readings use the same Cambridge numbers; they differ on what the numbers prove.

### 2.3 Electronic waste

De Vries and Stoll (2021, *Resources, Conservation and Recycling*) estimated the average economic lifespan of a mining ASIC at about **1.29 years** and annual e-waste at about **30.7 metric kilotonnes** — comparable to the small-IT-equipment waste of a country the size of the Netherlands — potentially rising toward 64 kilotonnes in high-price periods. Digiconomist's live monitor currently reads lower, around 23 kilotonnes a year, on different turnover assumptions. Industry respondents counter that ASICs physically last three to five years or more, that older machines cascade to cheaper-power regions rather than landfill, and that the 1.29-year figure models economic obsolescence, not disposal. The estimates are modelled inferences, not counts.

### 2.4 The counter-arguments, attributed

- **Stranded and flared gas.** Mining firms such as Crusoe Energy co-locate with oil fields to burn gas that would otherwise be flared or vented, reporting combustion efficiency around 99.9 per cent; Cambridge's 2025 report recorded about 507 MW of mining capacity on stranded natural gas. Supporters say this reduces methane emissions; critics reply it also prolongs fossil-fuel extraction economics and is a small share of the whole.
- **Grid balancing.** Because miners can switch off in seconds, operators and some grid studies present mining as a flexible load that can absorb surplus renewable generation and curtail during peak demand (as some Texas miners do under demand-response programmes). Critics answer that the same load raises overall demand and can raise prices for other consumers, and that curtailment is voluntary and priced, not guaranteed.
- **The per-transaction dispute.** Figures such as "over 1,000 kWh per transaction" (Digiconomist) are widely quoted and widely contested: network energy use is driven by hashrate and price, not by transaction count, so dividing one by the other is arithmetically possible but causally misleading, according to Cambridge-aligned researchers. The brief records the dispute rather than a single figure.

---

## 3. Regulation

### 3.1 United States

- **Spot ETFs.** Approved 10 January 2024 after the SEC lost the Grayscale court challenge; eleven products launched at once. 2026 has been a reversal year for flows (see Section 6): net flows for 2026 stood at about **−$5.0 billion through 25 November 2026** (SoSoValue), which would be the complex's first calendar year of net outflows.
- **Strategic Bitcoin Reserve.** On **6 March 2025**, Executive Order 14233 established a US Strategic Bitcoin Reserve and a separate Digital Asset Stockpile, capitalised with Bitcoin already held by the Treasury from criminal and civil forfeitures — estimated at roughly **200,000–328,000 BTC** depending on the count and date (the order itself gives no figure; tracker estimates vary). Reserve Bitcoin is not to be sold; the order authorises budget-neutral acquisition strategies but mandates no purchases. Senator Lummis's BITCOIN Act, proposing the purchase of 1 million BTC over five years, remains a bill, not law.
- **Market-structure and stablecoin law.** The GENIUS Act (2025) created the first federal framework for payment stablecoins. Broader market-structure legislation (the CLARITY Act) was still advancing through Congress as of late 2026.
- **Tax and reporting.** Bitcoin is treated as property for federal tax purposes; sales are taxable events. Broker reporting of digital-asset proceeds on Form 1099-DA phases in across 2025–2026 tax years. Mining income is taxable on receipt, and mining is not subject to the previously proposed excise tax on mining electricity, which was not enacted.
- **Stated risks from regulators and critics:** consumer losses in fraud schemes (Section 5), market manipulation in offshore venues, sanctions evasion, and — raised by some legislators — the fiscal and political exposure created by a government reserve in a volatile asset. Supporters of the reserve argue the opposite: that holding a scarce, non-sovereign asset is itself the hedge.

### 3.2 Major jurisdictions

- **European Union.** The Markets in Crypto-Assets Regulation (MiCA) has been fully applicable since 30 December 2024: one licensing regime for exchanges, custodians and stablecoin issuers across all 27 member states. MiCA does not ban Bitcoin ownership or proof-of-work mining.
- **China.** All cryptocurrency trading and mining have been prohibited since 2021 (People's Bank of China notice of September 2021, reaffirmed and updated by eight agencies on 6 February 2026). China had supplied an estimated 75 per cent of global hashrate in 2019 (Cambridge); the 2021 ban triggered the largest migration in mining history, though reporting in 2025 indicated some mining has quietly returned.
- **El Salvador.** The first country to make Bitcoin legal tender (September 2021) amended its law in 2025 as a condition of a $1.4 billion IMF programme: merchant acceptance is now voluntary, Bitcoin is no longer taken for taxes, and it is no longer mandatory legal tender — though it remains legal and the state continues to hold it. The Central African Republic's similar 2022 law was repealed in 2023. **As of late 2026, no country mandates Bitcoin acceptance.**
- **Elsewhere.** Russia legalised mining federally in late 2024. A small set of states (including Algeria, Bangladesh, Egypt, Nepal) ban crypto activity outright; most major economies (UK, Japan, Canada, Australia) regulate it through licensing and anti-money-laundering rules.

---

## 3A. What If Governments Regulate Bitcoin in Earnest?

### 3A.1 The levers governments actually hold

No government can rewrite Bitcoin's rules, seize its ledger, or switch the network off: there is no operator, no headquarters and no server to raid. What governments control is everything around it — the ramps. They license the exchanges and brokers where Bitcoin meets ordinary money; they decide whether banks may serve those businesses; they set the rules for ETFs, custodians and tax reporting; and they reach miners directly through energy contracts, licences and siting permits. The asymmetry is the whole story of this section: **the state governs nearly every door into and out of Bitcoin, but not the room itself.**

### 3A.2 The precedent: China, 2021

The experiment has already been run. China supplied an estimated 46 per cent of global hashrate in April 2021 (Cambridge mining map; the share had been 75.5 per cent in September 2019). Beijing's 2021 crackdown banned mining and then all crypto trading. Global hashrate bottomed at 57.47 EH/s on 27 June 2021 — more than half the network's computing power gone in weeks — and difficulty fell by about 28 per cent on 3 July, the largest downward adjustment in Bitcoin's history (Cambridge). Then the industry moved: by August 2021 the United States held 35.4 per cent of global hashrate and China's measured share was effectively zero; by 21 December 2021 total hashrate had recovered to 193.64 EH/s, back at pre-ban levels, and Cambridge's January 2022 data put the US at 37.84 per cent — with covert Chinese mining already re-emerging at 21.11 per cent. Trading by Chinese residents continued offshore and underground. A determined state expelled the industry from its territory; it did not stop the network.

### 3A.3 What heavy regulation would plausibly do — three readings

- **Supporters of regulation** argue that clear, firm rules are what Bitcoin has been missing: licensing and enforcement bring legitimacy, unlock institutional money, and give prosecutors clean tools against fraud. They note that the mining schemes in Section 5.1 were prosecuted under law that already exists — the argument is for more of that reach, not less.
- **Bitcoin advocates** argue the China precedent cuts the other way: squeeze the regulated ramps hard enough and activity migrates offshore and into self-custody, beyond the regulator's sight, while the network itself runs on. On this reading, overreach does not shrink Bitcoin; it shrinks the regulated, taxable, observable part of it.
- **Bitcoin's sceptics** answer that the ramps are precisely the point. Bitcoin's mainstream bid arrives through ETFs, exchanges and the stablecoin float (Section 6); cut banking and market access and, on this reading, the asset does not need to be banned to be shrunk — it dwindles to a self-custody niche held by the committed.

### 3A.4 What regulation cannot reach

Coins held in self-custody, transferred peer to peer, answer to no licensed intermediary, and the ledger itself sits outside any single jurisdiction. Where the legal fight over that boundary stands in the United States — sanctions law, code, and the Tornado Cash litigation — is covered in Section 1B and cross-referenced here rather than repeated.

### 3A.5 The open-market scenario: a government trading Bitcoin itself

Regulation polices the doors; this scenario walks through one. Suppose a government went further and ran open-market operations in Bitcoin — buying and selling BTC the way the Federal Reserve operates in Treasury bonds, or standing ready to exchange bonds for Bitcoin. That would cross a line the current US position is careful to hold: the Strategic Bitcoin Reserve (Section 3.1) is capitalised from forfeitures, and Executive Order 14233 authorises budget-neutral strategies but no purchases with public money.

- **The demand effect.** A sovereign buyer of last resort would be operating in a market capitalised at about $1.2 trillion (Section 6) whose daily trading is thin next to that figure. Even a modest programme, on any reading, would move the price — and would be understood by holders as a public backstop under it.
- **The legitimacy claim.** Supporters of the idea argue that central-bank or Treasury operations would settle Bitcoin's status outright: a reserve-grade asset, managed alongside gold and government bonds, with the state itself as a market participant.
- **The critics' case.** Opponents answer that this is public money propping the price of a private asset: a standing bid creates moral hazard for holders and miners alike, socialising the downside of a speculative market. And they state the contradiction plainly — a central bank managing the price of an asset whose founding claim is that no authority manages it.
- **The practical limits.** In the US, the Federal Reserve's open-market purchases are confined by law (Section 14 of the Federal Reserve Act) to government and agency securities; Bitcoin is not on the authorised list, so Fed operations in it would require Congress to act. A Treasury programme would face the same scale problem from the other side: a market this size cannot absorb government-scale flows without the flows becoming the price. And every coin bought imports Bitcoin's volatility — it halved between October 2025 and November 2026 — directly onto the public balance sheet.

### 3A.6 If governments stopped backing data centres

Mining does not stand apart from the data-centre industry; it competes inside it. Section 4.5 sets out why: industrial miners and AI data centres bid for the same scarce asset — permitted power capacity and grid connections — and AI customers currently pay multiples more per megawatt to rent it. So suppose governments withdrew their backing from data centres generally: slower permits, no grid priority, power deals and incentives withdrawn. Industrial mining in that jurisdiction would be squeezed first, before the network felt anything. Power is a miner's largest cost (Section 4.1), so dearer or scarcer electricity strands sites built on cheap contracts, and the weakest operators — those already producing at or below cost — fold or switch off.

What would not happen is damage to Bitcoin itself. The China precedent (Section 3A.2) is the controlling case: hashrate migrates to wherever power is permitted and cheap, and the difficulty adjustment lowers the bar for the miners who remain, so blocks keep arriving on schedule. The harm is real but it lands in a particular place — on mining companies, their workers, and the towns that hosted the halls — not on the chain's operation.

The wrinkle runs both ways, and both readings are heard. Miners argue that a slower AI build-out could ease the competition described in Section 4.5, leaving more permitted capacity — and cheaper power — for mining in some regions. Critics of both industries answer that the political fight is the same fight: communities opposing data centres over electricity prices and grid strain generally oppose mining halls on identical grounds, so a backlash against one is rarely a gift to the other.

### 3A.7 The moving industry: miner migration and regulatory arbitrage

The machines ship in containers. That single fact shapes everything governments can and cannot do to mining: the industry is the most mobile heavy industry ever built, and since 2021 it has redrawn its map roughly every two years.

- **China to the world (2021).** The first wave out of China (Section 3A.2) landed mainly in the United States — Texas above all, for cheap power, deregulated grid access and political welcome — and in Kazakhstan, which Cambridge's mining map put at 13.2 per cent of global hashrate by January 2022 after a peak near 18 per cent the previous autumn.
- **Kazakhstan's backlash (2022– ).** The welcome curdled fast. Electricity demand jumped about 8 per cent in 2021 against a normal 1–2 per cent (grid operator KEGOC), much of the new load unlicensed; blackouts followed, and mining became part of the grievance stack in the unrest of January 2022. From 24 January 2022 miners were disconnected from the grid, and the regime that replaced the free-for-all — mandatory licences, a per-kilowatt-hour mining tax, and a requirement to sell most mined coins through platforms in the Astana financial centre — drove the country's share down to low single digits within a few years.
- **Russia's two-handed turn (2024– ).** Russia legalised mining on 1 November 2024, with companies required to join a tax-service registry — then banned it year-round in the regions where the grid is short: the North Caucasus, the south of Irkutsk oblast in Siberia, and, from August 2026, Moscow and its region. Hashrate Index estimates nonetheless put Russia at roughly 16–18 per cent of global hashrate by 2025–26, second only to the United States; country estimates disagree sharply by method (Section 4.4), and all of them are estimates.
- **The stranded-energy frontier.** The newest hosts sell power that has no other buyer: Paraguay, at roughly 4 per cent of global hashrate (Hashrate Index, January 2026), mines on surplus hydroelectricity from the Itaipu dam that Paraguay cannot use or export in full; Ethiopia, at roughly 2.5 per cent, signed dozens of miners to buy output from the Grand Ethiopian Renaissance Dam, and its utility reported miners supplying about a third of its revenue — before a 2025 freeze on new permits, steep tariff rises, and drought curtailments in 2026 cut deliveries to protect households.

The driver underneath the map is scarcity, and it is not the scarcity of machines. Miners chase the world's cheapest stranded or surplus electricity, but a workable host needs three things at once — cheap power, grid room to deliver it, and a government that will tolerate the tenant — and very few places have all three for long. That is the industry's real geography: a short, shifting list of jurisdictions where the three coincide.

The regulatory consequence is read two ways, and both readings are honestly held. **Advocates** say mobility is the network's defence: an industry that can pack up and leave cannot be captured, taxed into obedience, or killed by any single state — the China precedent (Section 3A.2) is their proof, and every subsequent migration is the same mechanism working. **Critics** answer that the polite name for this is regulatory arbitrage: the industry flows toward the weakest oversight, bids up power prices and strains grids in host communities that never voted to host it, and can leave those towns holding stranded substations and empty halls when prices turn — Kazakhstan, where the backlash arrived within a year and the industry largely departed, is their documented case.

The honest limit cuts against the miners themselves. Mobility protects the network, not the companies: each move strands the capital that cannot be containerised — buildings, grid connections, power contracts, permits — and the industry's centre of gravity is shifting toward firms that cannot move at all. The large listed miners of Section 4.5 are now fixed to the permitted power assets they own, and the AI pivot makes them less mobile, not more: a data centre built for a ten-year AI contract is the opposite of a container of ASICs. The footloose miner of 2021 is becoming a utility-scale landlord — and landlords can be regulated where they stand.

---

## 4. Mining Itself

### 4.1 How the money works

A miner's revenue has two parts: the **block subsidy** (3.125 BTC per block since April 2024, about 450 BTC a day network-wide) and **transaction fees**, which in late November 2026 were unusually small — about **0.8 per cent of block rewards** in recent blocks (chain data, 28 November 2026). The industry yardstick is **hashprice**: revenue per unit of computing power per day. Hashprice was about **$105 per PH/s per day before the April 2024 halving**; on **21 November 2026 it fell to a record low near $26–29 per PH/s per day** (Hashrate Index / Luxor data as reported by industry press) — a fall of roughly three-quarters. One widely cited estimate (JPMorgan, late November 2026) put the average cost of producing one Bitcoin at about **$86,000** against a market price near $60,000; CoinShares put listed miners' weighted average cash cost at about **$75,500 in Q2 2026** against a quarter-end price of $58,400. Such estimates vary by method and fleet, but on all of them a large share of the industry was producing at or below cost in late 2026.

### 4.2 Difficulty and hashrate

Network hashrate — the total computing power pointed at Bitcoin — is estimated from block production against difficulty; it cannot be measured directly. In late November 2026 estimates cluster around **1,000–1,060 EH/s** (7-day averages; individual trackers vary), with difficulty around **134.8–145.1 trillion** depending on the adjustment epoch and tracker. Hashrate is down roughly 8 per cent year over year on some measures — reported as its first annual decline since the 2021 China ban — as high-cost machines switch off. That self-correction is the difficulty adjustment working as designed: when miners leave, difficulty falls (a −9.13 per cent adjustment on 14 November 2026 was among 2026's largest) and the survivors' share of rewards rises.

### 4.3 Hardware cycles

Mining is done almost entirely by ASICs — single-purpose machines that compute SHA-256 and nothing else. Each generation (the Antminer S19, S21 and successors from Bitmain, plus MicroBT's Whatsminer line) improves joules per terahash, and the fleet turns over on roughly the cycle described in Section 2.3. Two manufacturers dominate supply, which both supporters and critics flag: supporters as an industrial fact, critics as a supply-chain concentration risk on top of pool concentration.

### 4.4 Pools and centralisation

Almost all miners join pools to smooth income. Pool shares of blocks found (late November 2026, weekly/monthly windows, mempool and chain-data trackers):

| Pool | Share of blocks |
| --- | --- |
| Foundry USA | ~24–25% |
| AntPool | ~20–23% |
| F2Pool | ~15–17% |
| ViaBTC | ~8–9% |
| SpiderPool, Luxor, MARA Pool, others | remainder |

The top two pools together have at times accounted for close to half of all blocks, and the top three for over 60 per cent. The standard qualifications, made by researchers across the spectrum: pool share is not ownership — individual miners can switch pools in minutes, and a pool that misbehaved would lose its customers; but pool operators currently choose which transactions go into the templates of blocks their members find, which is why protocols such as Stratum v2 (returning template choice to individual miners) are being deployed. Cambridge's 2025 survey found the **United States accounted for 75.4 per cent of reported mining activity** among respondent firms — a survey share, not a census.

### 4.5 Listed miners and the AI pivot

The large industrial miners are public companies (MARA, Riot, CleanSpark, IREN, Core Scientific, TeraWulf, Cipher and others). Their filings show the margin structure plainly: revenue is the Bitcoin price times a subsidy that halves every four years, minus electricity, hardware depreciation and debt service — which is why miners behave as leveraged bets on the Bitcoin price. In 2026 the leverage cut the other way: MARA's Q3 2026 revenue fell 35 per cent year over year to $164.2 million even as its energised hashrate rose 18 per cent (company filings). Fourteen listed companies sold a combined 108,247 BTC during 2026 to fund operations and repay debt (industry tallies of filings, November 2026). The biggest strategic story of 2026 is the **pivot to AI data centres**: IREN and Core Scientific are winding down Bitcoin mining entirely in favour of AI computing contracts, with TeraWulf and Cipher also redirecting power — because the scarce asset they control is not the ASICs but permitted power capacity, which AI customers pay multiples more per megawatt to rent (company announcements; VanEck analysis, May 2026, called the pivot structural rather than temporary).

### 4.6 Home mining reality

At a record-low hashprice near $26–29 per PH/s per day, a modern home ASIC draws roughly 3–3.5 kW continuously; at typical residential electricity prices the power bill alone exceeds the expected mining revenue for most households, before hardware cost. Home mining persists mainly as a hobby, as heating reuse (the machine is a resistive heater that also mines), via lottery-style solo devices with a negligible chance of a block, or where electricity is exceptionally cheap. Anyone selling home-mining equipment on promised profits is selling against the arithmetic in Section 4.1 — which is the bridge to Section 5.

---

## 5. "The Ponzi Scheme That Has to Do With Miners"

Brian's phrase covers three different things that are often blurred together. They need to be kept apart, because the evidence for each is of a completely different kind.

### 5.1 Documented frauds: real Ponzi and pyramid schemes sold as "mining"

These are not arguments; they are court records. In each case the "mining" was the story told to investors, and the returns — where any were paid — came from later investors' money.

- **BitClub Network (2014–2019; at least $722 million).** Sold shares in purported Bitcoin mining pools and paid recruitment rewards for bringing in new investors. The US Department of Justice (District of New Jersey) charged five men in December 2019, describing BitClub as a fraudulent scheme that solicited money for shares of mining pools that did not operate as claimed; internal communications released by prosecutors had the operators privately calling investors "sheep." Promoters Jobadiah Sinclair Weeks and Joseph Frank Abel pleaded guilty to securities and tax offences in 2020; programmer Silviu Balaci pleaded guilty to wire-fraud and securities conspiracy. One necessary complication, recorded for accuracy: in July 2026 the indictment against alleged founder Matthew Goettsche was dismissed with prejudice, so the scheme's admitted participants were convicted while its alleged founder was not.
- **HashFlare / HashCoins (2015–2019; $577 million, about 440,000 customers).** A "cloud mining" service: customers bought contracts said to rent them a share of real mining capacity. According to the DOJ, the founders, Estonians Sergei Potapenko and Ivan Turõgin, operated less than 1 per cent of the mining capacity they sold, and the profit dashboards customers watched were falsified. They pleaded guilty to conspiracy to commit wire fraud in February 2025 and were sentenced in August 2025 to time served (about 16 months) with fines; prosecutors appealed the sentence as too lenient.
- **Mining Capital Coin (MCC) (to 2022; SEC: at least $8 million documented, 65,535 investors).** Sold "Mining Packages" promising **1 per cent daily returns**, supposedly generated by thousands of mining machines and trading robots. The SEC's April 2022 complaint states the quiet part directly: there was no mining, no robots and no trading — MCC's only revenue source was its investors. In August 2025 a federal judge awarded the SEC a default judgment of over **$46 million** against MCC and founders Luiz Carlos Capuci Jr. and Emerson Sousa Pires.
- **AirBit Club (2015–2020; about $100 million).** Sold "memberships" promising guaranteed daily profits from crypto mining and trading; the DOJ (Southern District of New York) established that no mining or trading took place and the investor portal showing "profits" was fabricated. Co-founder Pablo Renato Rodriguez was sentenced to **12 years** in September 2023; promoters and the scheme's lawyer received sentences of one to five years; about $100 million in assets was ordered forfeited.
- **VBit Technologies (2018–2022; SEC complaint filed 17 December 2025 — allegations, not yet adjudicated).** The SEC alleges founder Danh C. Vo raised over **$95.6 million from about 6,400 investors** through "Hosting Agreements" promising passive income from mining rigs, sold agreements for far more rigs than VBit operated, and misappropriated **$48.5 million** (gambling, gifts to family) before leaving the United States. The complaint is also legally significant beyond the fraud allegation: the SEC argues such hosting agreements are **investment contracts under the Howey test** — securities — because buyers depended entirely on the operator's efforts. That position, if upheld, reaches every similar hosting business, honest or not.

Across just these five cases: well over a billion dollars and more than half a million customers, on the figures in the indictments and complaints themselves.

### 5.2 The structural argument: "Bitcoin itself is a Ponzi dynamic"

A separate claim, made by named critics, is that Bitcoin's economics — mining included — resemble a Ponzi scheme even without a fraudster:

- Agustín Carstens (then head of the Bank for International Settlements) called Bitcoin "a combination of a bubble, a Ponzi scheme and an environmental disaster" (2018, quoted approvingly by ECB board member Benoît Cœuré).
- An ECB working paper by Ulrich Bindseil and Jürgen Schaaf (October 2024) argued, in the language of bubble theory, that Bitcoin's price rests on the expectation of selling to later buyers, so gains to early holders are a transfer from latecomers and non-holders — the "greater fool" structure. (The paper stopped short of the word Ponzi; academic supporters of Bitcoin published a detailed rebuttal accusing the authors of methodological errors and of a conflict of interest, since the ECB is developing a digital euro.)
- Applied to miners specifically, the argument runs: miners' costs are real (electricity, hardware) but their revenue exists only because new money keeps entering the system to buy the newly mined coins at rising prices; miner equities and cloud contracts were then promoted to retail investors as exposure to that flow. On this view the mining industry is the visible, industrial end of a greater-fool chain.

**The strongest rebuttals**, also attributed: (i) a Ponzi scheme requires a central operator who solicits funds and promises returns — Bitcoin has no operator, takes no deposits and promises nothing; the protocol's rules and supply are public and independently verifiable, the opposite of a Ponzi's opacity; (ii) early investors in a Ponzi are paid out of new investors' deposits by the operator — on an exchange, a seller is paid by a buyer in an open market transaction, which is true of every traded asset including shares and houses, so the criterion as stated proves too much; (iii) a Ponzi collapses by construction when inflows stop, because liabilities are fixed promises — Bitcoin has survived multiple 75–85 per cent drawdowns and the total cessation of whole markets (China, 2021) without any promise being defaulted on, because there are no promises; (iv) whatever one thinks of its value, Bitcoin does a verifiable job — settling transactions on a public ledger — whereas the schemes in 5.1 did not do the thing they sold at all. Critics reply to (ii) and (iv) that a market can still be a bubble or a chain-letter in effect even if it is nobody's fraud — which is why careful writers on the critical side (including the ECB authors) usually say "bubble" or "greater fool," not "Ponzi."

### 5.3 The grey zone: legal, but built on the same hopes

Between prosecuted fraud and the open market sits a band of practices that are not (or not yet) crimes:

- **Miner stock promotion cycles.** In bull markets, listed miners have traded at large premiums to the value of the Bitcoin they could mine, and some raised equity aggressively at those premiums — diluting shareholders to buy machines whose output was worth less than the capital raised, a pattern financial press coverage documented through the 2021 cycle and again around the 2024–25 peak. Legal and disclosed in filings; the losses arrive via the share price.
- **Hosting-contract traps.** The legitimate version of what VBit allegedly faked: retail customers buy a machine hosted at a distant facility, pay monthly hosting and electricity fees that can be raised, cannot easily verify their specific machine's output, and discover that exit means shipping a depreciating ASIC across a continent. The SEC's Howey argument in the VBit case (5.1) is aimed at exactly this structure.
- **Hashprice collapse after halvings.** Every halving mechanically halves the subsidy half of miner revenue. After April 2024 hashprice fell from about $105 to record lows near $26–29 by November 2026 (Section 4.1), stranding contracts and machines bought on pre-halving assumptions — including retail cloud-mining and hosting contracts priced for the old revenue. No one committed fraud by scheduling the halving; it was in the code since 2009. But products sold to retail buyers rarely foregrounded it.

### 5.4 The definitional test

A Ponzi scheme, in the standard legal and reference definition, is a fraud in which: **(1)** an operator solicits investments; **(2)** returns are promised or implied at rates the underlying activity cannot produce; **(3)** earlier investors are paid from later investors' money rather than from genuine profits; **(4)** the real state of affairs is concealed; and **(5)** the scheme necessarily collapses when new money slows.

Applied point by point:

| Test | 5.1 The named "mining" schemes | 5.2 Bitcoin the protocol | 5.3 Grey-zone practices |
| --- | --- | --- | --- |
| Central operator soliciting funds | Yes | **No** — no operator exists | Yes (the selling company) |
| Returns promised | Yes (up to 1% daily) | **No** — none promised by anyone with authority | Sometimes implied in marketing |
| Early paid from late money | Yes — the core of each case | **No** — market sales between strangers; no pooled payouts | Not typically; losses come via price and fees |
| Concealment | Yes — fake dashboards, phantom rigs | **No** — public ledger, open-source code | Partial — fee and exit terms in fine print |
| Collapse by construction | Yes | **No** — no fixed liabilities to default on | Individual firms fail; no systemic promise |

**Conclusion of the section.** The Ponzi schemes "to do with miners" are real, documented and prosecuted — and in every proven case the mining was fake or grossly oversold, which is precisely what made them Ponzi schemes rather than mining businesses. The claim that Bitcoin itself is a Ponzi scheme does not survive the definitional test on any of the five criteria, which is why its most credible critics argue "bubble" and "greater fool" instead. The grey zone in between — promotion, hosting contracts, halving-blind retail products — is where most ordinary people actually lost money, and it is the least examined of the three.

---

## 6. How Much Is Actually In Bitcoin — and How Much Is "Propped Up"?

Brian's follow-up question: how much money is really in Bitcoin, versus how much of its apparent value is leverage, stablecoin float and fund flows holding it up? Four measurable quantities answer most of it. All figures are as of late November 2026 and dated individually.

### 6.1 Market value versus realised value

- **Market capitalisation** — price times supply — was about **$1.20 trillion on 24 November 2026** (price about $59,791), down from about **$2.49 trillion on 6 October 2025** at the peak (Coin Metrics series). This is the number headlines quote. It is not money that anyone put in; it is the last traded price multiplied by every coin, including coins that have not moved in a decade.
- **Realised capitalisation** values each coin at the price on the day it last moved on-chain — the closest available estimate of the aggregate cost basis of current holders. Implied from the same series: about **$1.07 trillion on 24 November 2026**, a realised price of about **$53,100** per coin.
- **The ratio (MVRV)** was **1.13 on 24 November 2026** (Coin Metrics 1.1260; CoinGlass 1.1243 — two independent providers agree). In plain terms: **the market price sat only about 13 per cent above what holders, in aggregate, appear to have paid.** At the October 2025 peak the same ratio was 2.29 — the market was priced at more than double the aggregate cost basis. At the bottoms of 2015, 2018 and 2022 the ratio fell below 1.0; in June 2026 it reached 1.10.

### 6.2 Leverage

Bitcoin futures and perpetual-swap **open interest was about $40.5 billion on 28 November 2026** (CoinGlass-aggregated venue data) — about **3.4 per cent of market capitalisation** — and had **fallen about 24 per cent in 30 days** while price fell about 23 per cent, a pattern data providers classify as long unwinding: leveraged positions being closed, not added. (Aggregators differ by venue coverage — narrower trackers read $26–38 billion for the same day; the direction and rough scale agree.) Whatever else is true of the current market, at the time of writing leverage is leaving, not propping.

### 6.3 The stablecoin float

Stablecoins are the crypto market's cash. Total supply was about **$283–285 billion in late November 2026** (DefiLlama: $285.2 billion on 19 November; about $283.7 billion all-pegs on 27 November), down roughly **$30 billion from the record of about $313–315 billion set on 17 May 2026** (providers differ slightly on the peak level). A shrinking stablecoin float means less dollar liquidity parked inside crypto markets than six months ago — again, contraction, not propping, at present.

### 6.4 The ETF bid

US spot Bitcoin ETFs — the institutional bid of 2024–25 — held about **$72–78 billion in late November 2026** (SoSoValue: $72.0 billion on 25 November; $77.7 billion a week earlier), about **5.9–6 per cent of Bitcoin's market value**, after record monthly net outflows of about **$5.4 billion in November 2026** and roughly **$5.0 billion of net outflows for 2026 as a whole** (SoSoValue/Farside tallies). Most of the fall in ETF assets is the price fall, not redemptions: in November's worst stretch the funds' assets fell about 30 per cent while net redemptions were about 5 per cent of holdings. The ETFs remain a large, real holder — and in 2026 they have been a net seller at the margin.

### 6.5 The caveats, stated plainly

- **Realised cap is a cost-basis estimate, not a bank statement.** It values coins at last-movement prices; many movements are not purchases (wallet reshuffles, exchange transfers, lost keys), and coins lost forever still count at their last-moved price. Coin Metrics itself calls it "a gross approximation of bitcoin's aggregate cost basis."
- **True net fiat inflow is not directly measurable.** No data source can total the actual dollars that have entered Bitcoin net of dollars taken out; realised cap is the standard proxy, and estimates of the ratio between market cap and true net inflow vary widely by method. Anyone quoting a single precise figure for "money actually in Bitcoin" is overstating what the data can say.
- **"Propped up" should be tied to measurables.** The honest version of the claim points at the quantities above: the leverage ratio (open interest to market cap), the stablecoin float's direction, ETF flows, and the MVRV premium over cost basis. On every one of those measures, late November 2026 shows a market that has de-rated toward its cost basis with leverage and liquidity draining — the opposite configuration from the October 2025 peak, when MVRV was 2.29 and each of those props was at its maximum. Whether the props return is a market question, not a factual one, and this brief takes no position on it.

---

## 7. Open Questions for the Project

1. Which of the three stories in Section 5 does the project most want to tell — the prosecuted frauds (documented, dramatic, settled), the structural argument (contested, definitional), or the grey zone (where most retail losses actually happened)?
2. Should the project name living companies and funds (miner equities, hosting firms) from their public filings, with the legal care that requires?
3. The October 2025 peak and the 2026 decline give a live case study: does the project want to use the current cycle — record hashprice lows, the AI pivot, ETF outflows — as its present-day spine?
4. On energy, whose number leads: Cambridge's survey-based 138 TWh and 52.4 per cent sustainable mix, or the higher live-index range — and how does the project show the dispute fairly rather than picking one?
5. What is the project's answer to the strongest version of each side: for sceptics, that a fixed-supply asset with no cash flows is a greater-fool structure; for supporters, that an operator-less, fully auditable system cannot be a Ponzi scheme by definition?
6. Does the project examine who actually lost money in the mining schemes of Section 5.1 — the victim profile (often retirees and immigrant communities targeted by promoters) is documented in the court filings and largely unreported?
7. How should the project treat the US Strategic Bitcoin Reserve — as adoption, as risk, or as an open political question?
8. What would change each side's mind? A useful closing test: ask what evidence would falsify the bull case and the sceptic case respectively, and whether either side can state one.

---

## Sources (principal)

- Nakamoto, S. (2008), *Bitcoin: A Peer-to-Peer Electronic Cash System*.
- bitcoin.org, Bitcoin Halving tracker (block heights, subsidy schedule), November 2026.
- Cambridge Centre for Alternative Finance, *Digital Mining Industry Report* (April 2025) and the Cambridge Bitcoin Electricity Consumption Index (CBECI); Cambridge Bitcoin mining map updates (October 2021 and May 2022) for country hashrate shares and the 2021 China-ban hashrate series.
- Federal Reserve Act, Section 14 (authorised open-market assets).
- De Vries, A. & Stoll, C. (2021), "Bitcoin's growing e-waste problem," *Resources, Conservation and Recycling*.
- Executive Order 14233 (6 March 2025), Establishment of the Strategic Bitcoin Reserve and United States Digital Asset Stockpile.
- EU Markets in Crypto-Assets Regulation (MiCA), fully applicable 30 December 2024.
- US DOJ, District of New Jersey: BitClub Network indictments and guilty-plea releases (2019–2022); dismissal as to Goettsche (July 2026).
- US DOJ, Western District of Washington: HashFlare guilty pleas and sentencing (2025).
- SEC v. MCC International Corp. (Mining Capital Coin), complaint (April 2022) and default judgment (August 2025).
- US DOJ, Southern District of New York: AirBit Club sentencing releases (2023).
- SEC v. Danh C. Vo (VBit Technologies), Litigation Release No. 26448 and complaint (17 December 2025) — allegations pending.
- Bindseil, U. & Schaaf, J. (ECB Working Paper, October 2024) and the published academic rebuttal (Satoshi Action Fund et al., October 2024).
- CoinGecko and CoinMarketCap listings for BTC, BCH, BSV, BTG, BCD, XEC and WBTC (prices and market capitalisations, 26–28 November 2026); *COPA v Wright*, UK High Court judgment (March 2024).
- Coin Metrics (market cap, realised cap, MVRV series, November 2026); CoinGlass (MVRV, futures open interest, 24–28 November 2026); DefiLlama (stablecoin supply, November 2026); SoSoValue and Farside Investors (US spot ETF assets and flows, November 2026).
- Chainalysis, "What is address clustering?" (glossary, accessed November 2026); US DOJ and IRS Criminal Investigation, Bitfinex seizure release (8 February 2022) and SDNY sentencing releases (November 2024); TRM Labs case summary (total recoveries of roughly $10 billion per forfeiture filings).
- Treasury/IRS digital-asset broker regulations, T.D. 10000 (July 2024), and IRS Form 1099-DA instructions (2025–2026 revisions); Public Law 119-5 (10 April 2025), repealing the DeFi broker rule under the Congressional Review Act.
- *Van Loon v. Department of the Treasury*, Fifth Circuit (26 November 2024); OFAC delisting of Tornado Cash (21 March 2025), co-founder Roman Semenov's individual listing retained; US DOJ (SDNY): Samourai Wallet guilty pleas (30 July 2025) and sentencings (November 2025); *United States v. Storm* — verdict (6 August 2025), acquittal motion pending and retrial scheduled for 26 April 2027 (status as reported to November 2026).
- Company filings: Strategy Form 8-K series (November 2026); MARA Holdings Q3 2026 results; IREN and Core Scientific AI-transition announcements (2026).
- Hashrate Index / Luxor hashprice data as reported November 2026; JPMorgan and CoinShares mining-cost estimates (Q2–November 2026) — methods differ; treated as estimates.
- Mining geography and migration (Section 3A.7): Cambridge Bitcoin mining map country shares (2021–22); Hashrate Index country estimates (Paraguay, January 2026; Russia, 2025–26) — estimates that disagree by method; KEGOC statements and Kazakh licensing law (2023) for the Kazakhstan backlash; Russian federal mining law (in force 1 November 2024) and subsequent regional-ban decrees (2024–2026); Ethiopian Electric Power reporting and Bloomberg reporting on miner revenue share (2025–2026).

*Figures are as of the dates stated. This brief is research material for a creative project; it is not financial advice.*
