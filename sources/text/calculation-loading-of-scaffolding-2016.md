# External Links

Agency: JKKP
Source: https://dosh.gov.my/wp-content/uploads/2025/01/Calculation-Loading-of-Scaffolding-2016.xls
Type: guideline; status: current

===== SHEET: loading =====

1)	LOADING													
				WEIGHT (KG)	LIFT	BIL	SIZE	TOTAL (KG)						
	1.0	FRAME		15.6	26.0			405.59999999999997						
	2.0	CROSS BRACE		4.2	25.0	2.0		210.0						
	3.0	JOINT PIN		0.5	25.0	2.0		25.0						
	4.0	JACK BASE		4.9		2.0		9.8						
	5.0	TIE BACK		2.2	8.0			17.6						
	6.0	BRACING TUBE		7.0	1.5	2.0	1.8	37.800000000000004						
	7.0	NETTING		1.2		9.0		10.799999999999999						
	8.0	LADDER		29.3	25.0		0.5	366.25						
	9.0	CATWALK BORD		15.8	24.0		0.5	189.60000000000002						
	10.0	GUARD RAIL		3.6		75.0		270.0						
						TOTAL		1542.4499999999998						
		LIVE LOAD						450.0						
		*References												
		ringan	sederhana	berat										
		225kg	450kg	675kg										
		TOTAL LOADING						1992.4499999999998	0.0	<2000				
										*References				
										2000 per leg				
		Factor of safety (FOS)		*References										
		≥	4.0	Allowable load from technical data (Catalogue)				5000.0						
								2.5094732615623982						
2)	WIND LOAD							m/s						
		Basic wind speed	Vs=VS1.S2.S3				V	30.0						
		Design Wind Speed												
		S1	S2	S3										
		1.0	1.0	1.0										
							V	30.0						
							k	0.63	*Refer Table Dynmatic Wind Load Pressure					
		DYNAMIC WIND PRUSSURE , q					Vs²	0.9						
		q=kVs²	kN/m²				q	0.5670000000000001						
		Maximum tension pressure coefficient						-0.5670000000000001						
3)	WALL TIE													
		Area				length		4.5	m					
		*Refer to Front view scaffold drawing				width		3.6	m					
						area		16.2	m²					
		Tension on Wall Tie due to wind load		= Area x tension pressure coefficient x Dynamic wind pressure										
		*References						4.592700000000001	kN					
		drop in	12-16 mm											
		M12	M16											
		30Mpa	20Mpa											
		4.9kN	5.6kN											
		Strength of weld						483.0	N/mm					
		*Refences												
		80 mm both side		38640.0	N									
		single site >40mm fillet weld		38.64	kN	>		4.592700000000001	kN					
4)	Check Adequancy of G.I Pipe													
		Worst Scenario		Total Load				1992.4499999999998						
		(Total load x Gravity ) / 2 legs		Gravity				9.81						
								19545.9345						
				Per leg				9772.96725	N					
	G.I Pipe (m)													
	a)	Lift height	1.7	1.7	2.8899999999999997									
	b )	Bay width	1.8	1.8	3.24									
	*reference				6.13									
								2.4758836806279896	m					
				F				2475.8836806279896	mm					
		Equilibrium of vertical force at poit B Or C												
		(Total load per leg x (F/lift height)						14233.370662109885	N					
								14.233370662109884	kN					
			Table 1											
			Member	Force	Type			9772.96 N		9772.96 N				
			AB	10347.17N	compression									
			BC	10347.17N	tension									1.7
			CD	10347.17N	compression									
			BE	14232.87N	tension		A		B		C			D
			CF	14232.87N	tension			1.8			1.8		1.8	
	a) Section properties of pipe													
		Section area		A				292.8	mm²					
				Py				275.0	N/mm²					
				r				16.5	mm					
		b) check compression												
		Max compression = √(Total vertical force² - Total load per leg² )						10347.847676470592	N					
		effective length, L						1800.0	mm					
		Slenderness ratio= L/r						109.0909090909091						
		Compression Strength						139.0	N/mm²					
		compression capacity of section						40699.200000000004	N	>	Maximum compression			OK
		c) Check Tension												
		Max.Tension Force (Refer Table 1)						14232.87	N					
		Tension capacity of section (Py x Area)						80520.0	N	>	Maximum tension force			OK
		d) Check Shear												
		Max.Shear Force						9772.96725						
		Shear Capacity Force = k² x section area x Py						31958.388000000006	N	>	Maximum shear force			OK
5)	Soil Stress													
		Try 50 x 100 timber as sole plate and assuming soil bearing capacity of 7.5 tones/m² (or=7500 kg/m²)												
		Maximum Loading per Standerd (leg) of Scaffold = Total load /2						996.2249999999999	kg					
						Area		0.18000000000000002	m²					
		Soil Stress												
		Maximum loading /  base plate area						5534.583333333332	kg/m²					
								5.534583333333332	Tones per metre square					
								*refer Appendix						
								5.534583333333332	<	Assuming SBC				
	Appendix													
Table of Soil Bearing Capacity  (SBC) (in unit tones per square metre)														
		SAND	LOOSE	10 - 20										
			COMPACT	20 - 40										
		SANDY GRAVEL	LOOSE	20 -40										
			COMPACT	40 -60										
			HARD	30 -60										
			SOFT	15.0										
		ROCK	VERY HARD	120.0										
			MODERATELY HARD	50 - 120										
			SOFT	20.0										
		CLAY	VERY STIFF	30 - 60										
			STIFF	15 - 30										
			FIRM	7.5 - 15										
			SOFT-LESS THAN	7.5										
		SANDY CLAY	STIFF	15 - 30										
			FIRM	7.5 - 15										
			SOFT-LESS THAN	7.5
