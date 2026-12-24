# -*- coding: utf-8 -*-
"""Genera public/vendor/censo/abx.json: biblioteca de antibióticos y bacterias de La Ronda (v73).

Uso:  python3 -I tools/abx_build.py public/vendor/censo/abx.json

Niveles de cobertura (bacteria -> antibiótico):
  p = de elección cuando la cepa es sensible
  a = activo, alternativa
  v = según antibiograma: resistencia adquirida frecuente o actividad variable
  r = no cubre, o no se usa por resistencia esperada o muy frecuente
Sin dosis: cada antibiótico enlaza a su ficha del recetario (campo rx).
"""
import json, sys, datetime

REV = '2026-12-24'

# ---------------------------------------------------------------- referencias
# chk = fecha en que se abrió en línea para esta versión; sin chk = cita de referencia no reabierta.
REFS = {
 'eucast': dict(t='EUCAST. Intrinsic resistance and unusual phenotypes, v3.3 (2021), y Expected resistant phenotypes, v1.2 (2023). European Committee on Antimicrobial Susceptibility Testing.', chk=REV),
 'idsa_amr26': dict(t='Tamma PD, Bonomo RA, Heil EL, Justo JA, Satlin MJ, Mathers AJ. Infectious Diseases Society of America 2026 Guidance on the Treatment of Antimicrobial-Resistant Gram-Negative Infections. Clin Infect Dis. 2026. doi:10.1093/cid/ciag481 (vigente al 1 de marzo de 2026).', chk=REV),
 'cefid26': dict(t='Sharara SL, Hsu AJ, Simner PJ, Tamma PD. Optimizing cefiderocol use in clinical practice. Curr Opin Infect Dis. 2026;39(6):628-641. doi:10.1097/QCO.0000000000001243', chk=REV),
 'ins25': dict(t='Instituto Nacional de Salud (Colombia). Resultados nacionales 2025 de la vigilancia de resistencia bacteriana en UCI (WHONET), según nota de Consultorsalud del 25 de septiembre de 2026 sobre el protocolo de vigilancia publicado por el INS. Cifra = porcentaje de aislamientos probados que fueron resistentes.', chk=REV),
 'ant25': dict(t='Secretaría Seccional de Salud de Antioquia. Informe del evento resistencia bacteriana, departamento de Antioquia, 2025 (incluye comparación con datos nacionales del INS 2024 y genes de carbapenemasas del laboratorio departamental).', chk=REV),
 'ats_cap19': dict(t='Metlay JP, Waterer GW, Long AC, et al. Diagnosis and treatment of adults with community-acquired pneumonia. Official clinical practice guideline of the ATS and IDSA. Am J Respir Crit Care Med. 2019;200(7):e45-e67.'),
 'idsa_hap16': dict(t='Kalil AC, Metersky ML, Klompas M, et al. Management of adults with hospital-acquired and ventilator-associated pneumonia: 2016 clinical practice guidelines by the IDSA and the ATS. Clin Infect Dis. 2016;63(5):e61-e111.'),
 'idsa_men04': dict(t='Tunkel AR, Hartman BJ, Kaplan SL, et al. Practice guidelines for the management of bacterial meningitis. Clin Infect Dis. 2004;39(9):1267-1284.'),
 'idsa_ssti14': dict(t='Stevens DL, Bisno AL, Chambers HF, et al. Practice guidelines for the diagnosis and management of skin and soft tissue infections: 2014 update by the IDSA. Clin Infect Dis. 2014;59(2):e10-e52.'),
 'idsa_mrsa11': dict(t='Liu C, Bayer A, Cosgrove SE, et al. Clinical practice guidelines by the IDSA for the treatment of methicillin-resistant Staphylococcus aureus infections in adults and children. Clin Infect Dis. 2011;52(3):e18-e55.'),
 'aha_ie15': dict(t='Baddour LM, Wilson WR, Bayer AS, et al. Infective endocarditis in adults: diagnosis, antimicrobial therapy, and management of complications. A scientific statement from the AHA. Circulation. 2015;132(15):1435-1486.'),
 'idsa_iai10': dict(t='Solomkin JS, Mazuski JE, Bradley JS, et al. Diagnosis and management of complicated intra-abdominal infection in adults and children: guidelines by the SIS and the IDSA. Clin Infect Dis. 2010;50(2):133-164.'),
 'idsa_cdi21': dict(t='Johnson S, Lavergne V, Skinner AM, et al. Clinical practice guideline by the IDSA and SHEA: 2021 focused update guidelines on management of Clostridioides difficile infection in adults. Clin Infect Dis. 2021;73(5):e1029-e1044.'),
 'idsa_uti11': dict(t='Gupta K, Hooton TM, Naber KG, et al. International clinical practice guidelines for the treatment of acute uncomplicated cystitis and pyelonephritis in women: 2010 update by the IDSA and ESCMID. Clin Infect Dis. 2011;52(5):e103-e120.'),
 'idsa_gas12': dict(t='Shulman ST, Bisno AL, Clegg HW, et al. Clinical practice guideline for the diagnosis and management of group A streptococcal pharyngitis: 2012 update by the IDSA. Clin Infect Dis. 2012;55(10):e86-e102.'),
 'idsa_diar17': dict(t='Shane AL, Mody RK, Crump JA, et al. 2017 IDSA clinical practice guidelines for the diagnosis and management of infectious diarrhea. Clin Infect Dis. 2017;65(12):e45-e80.'),
 'idsa_cvc09': dict(t='Mermel LA, Allon M, Bouza E, et al. Clinical practice guidelines for the diagnosis and management of intravascular catheter-related infection: 2009 update by the IDSA. Clin Infect Dis. 2009;49(1):1-45.'),
 'idsa_sinus12': dict(t='Chow AW, Benninger MS, Brook I, et al. IDSA clinical practice guideline for acute bacterial rhinosinusitis in children and adults. Clin Infect Dis. 2012;54(8):e72-e112.'),
 'cdc_sti21': dict(t='Workowski KA, Bachmann LH, Chan PA, et al. Sexually transmitted infections treatment guidelines, 2021. MMWR Recomm Rep. 2021;70(4):1-187.'),
 'acg_hp24': dict(t='Chey WD, Howden CW, Moss SF, et al. ACG clinical guideline: treatment of Helicobacter pylori infection. Am J Gastroenterol. 2024;119(9):1730-1753.'),
 'acog_gbs20': dict(t='American College of Obstetricians and Gynecologists. Prevention of group B streptococcal early-onset disease in newborns. Committee Opinion No. 797. Obstet Gynecol. 2020;135(2):e51-e72.'),
 'cdc_pert05': dict(t='Tiwari T, Murphy TV, Moran J. Recommended antimicrobial agents for the treatment and postexposure prophylaxis of pertussis: 2005 CDC guidelines. MMWR Recomm Rep. 2005;54(RR-14):1-16.'),
 'cdc_rick16': dict(t='Biggs HM, Behravesh CB, Bradley KK, et al. Diagnosis and management of tickborne rickettsial diseases: Rocky Mountain spotted fever and other spotted fever group rickettsioses, ehrlichioses, and anaplasmosis — United States. MMWR Recomm Rep. 2016;65(2):1-44.'),
 'who_lepto03': dict(t='World Health Organization, International Leptospirosis Society. Human leptospirosis: guidance for diagnosis, surveillance and control. Ginebra: OMS; 2003.'),
 'who_tb22': dict(t='World Health Organization. WHO consolidated guidelines on tuberculosis. Module 4: treatment. Drug-susceptible and drug-resistant tuberculosis treatment, 2022 update. Ginebra: OMS; 2022.'),
 'merino18': dict(t='Harris PNA, Tambyah PA, Lye DC, et al. Effect of piperacillin-tazobactam vs meropenem on 30-day mortality for patients with E. coli or Klebsiella pneumoniae bloodstream infection and ceftriaxone resistance: the MERINO randomized clinical trial. JAMA. 2018;320(10):984-994.'),
 'aap_om13': dict(t='Lieberthal AS, Carroll AE, Chonmaitree T, et al. The diagnosis and management of acute otitis media. Pediatrics. 2013;131(3):e964-e999.'),
 'murray': dict(t='Murray PR, Rosenthal KS, Pfaller MA. Microbiología médica. 9.ª ed. Elsevier; 2021.'),
 'mandell': dict(t='Bennett JE, Dolin R, Blaser MJ, eds. Mandell, Douglas y Bennett. Enfermedades infecciosas: principios y práctica. 9.ª ed. Elsevier; 2020.'),
}

# ---------------------------------------------------------------- antibióticos
# fam = grupo para filtrar; rx = ids del recetario de La Ronda (ahí están las dosis con su fuente)
A = []
def ab(id, n, fam, mech, esp, no, rx=(), nota='', src=('mandell','murray'), alias=''):
    A.append(dict(id=id, n=n, fam=fam, mech=mech, esp=esp, no=no, rx=list(rx), nota=nota, src=list(src), alias=alias))

BL = 'Betalactámico: se une a las proteínas fijadoras de penicilina (PBP) y bloquea el último paso de la síntesis del peptidoglicano de la pared. Es bactericida y depende del tiempo que la concentración pase por encima de la CIM.'

ab('penicilina', 'Penicilina G (cristalina y benzatínica)', 'Penicilinas', BL,
   'Estreptococos (S. pyogenes, S. agalactiae, viridans y neumococo sensible), Treponema pallidum, Leptospira, Neisseria meningitidis sensible y Clostridium distintos de C. difficile.',
   'S. aureus (más del 90 % produce penicilinasa), enterobacterias, Pseudomonas, Bacteroides fragilis y bacterias sin pared (Mycoplasma).',
   rx=('penicilina-g-cristalina','penicilina-benzatinica','penicilina-v'), alias='bencilpenicilina penicilina v fenoximetilpenicilina')
ab('ampicilina', 'Ampicilina y amoxicilina', 'Penicilinas', BL + ' La aminopenicilina atraviesa mejor la membrana externa de algunos gramnegativos.',
   'Lo mismo que la penicilina más Enterococcus faecalis, Listeria y algunos gramnegativos que no producen betalactamasa (H. influenzae, E. coli y Proteus sensibles).',
   'Productores de betalactamasa (S. aureus, Moraxella, muchas E. coli y H. influenzae), Klebsiella (resistencia esperada), Pseudomonas y anaerobios del abdomen.',
   rx=('ampicilina','amoxicilina'))
ab('amoxi-clav', 'Amoxicilina con ácido clavulánico', 'Penicilinas', BL + ' El clavulánico es un inhibidor suicida de betalactamasas de clase A, así que devuelve la actividad frente a productores de penicilinasa y betalactamasas de amplio espectro (no BLEE de forma confiable).',
   'Lo de la amoxicilina más S. aureus sensible a meticilina, H. influenzae y Moraxella productores de betalactamasa, enterobacterias comunitarias y anaerobios (incluido Bacteroides).',
   'SARM, Pseudomonas, Acinetobacter, productores de AmpC (Enterobacter, Citrobacter freundii, Serratia) y bacterias atípicas.',
   rx=('amoxicilina-clavulanico',))
ab('amp-sulb', 'Ampicilina con sulbactam', 'Penicilinas', BL + ' El sulbactam inhibe betalactamasas y además se une a las PBP de Acinetobacter, por eso tiene actividad propia contra él.',
   'Similar a amoxicilina con clavulánico por vía IV, más Acinetobacter baumannii (actividad del sulbactam, en dosis altas).',
   'SARM, Pseudomonas, productores de AmpC y BLEE de forma confiable. La IDSA ya no la recomienda para infección intraabdominal de la comunidad por la resistencia de E. coli.',
   rx=('ampicilina-sulbactam',), src=('idsa_iai10','idsa_amr26','eucast'))
ab('oxacilina', 'Oxacilina y dicloxacilina', 'Penicilinas', BL + ' Su cadena lateral las protege de la penicilinasa estafilocócica.',
   'S. aureus sensible a meticilina (SAMS) y estreptococos.',
   'SARM y la mayoría de estafilococos coagulasa negativos, enterococo, gramnegativos y anaerobios.',
   rx=('oxacilina','dicloxacilina'), src=('idsa_ssti14','aha_ie15','mandell'), alias='cloxacilina antiestafilococica')
ab('pip-tazo', 'Piperacilina con tazobactam', 'Penicilinas', BL + ' La piperacilina entra en Pseudomonas y el tazobactam protege frente a muchas betalactamasas.',
   'Amplio: enterobacterias, Pseudomonas aeruginosa, anaerobios (B. fragilis), E. faecalis, estreptococos y SAMS.',
   'SARM, E. faecium, Stenotrophomonas, carbapenemasas. En bacteriemia por BLEE fue inferior a meropenem (MERINO) y no se recomienda para AmpC invasiva.',
   rx=('piperacilina-tazobactam',), src=('merino18','idsa_amr26','idsa_hap16'))

ab('cefazolina', 'Cefazolina y cefalexina', 'Cefalosporinas', BL + ' Primera generación: buena afinidad por PBP de grampositivos.',
   'SAMS y estreptococos; algunas E. coli, Klebsiella y Proteus mirabilis de la comunidad. Es la de la profilaxis quirúrgica.',
   'SARM, enterococo (resistencia esperada a todas las cefalosporinas), Listeria, Pseudomonas, anaerobios del abdomen, H. influenzae productor de betalactamasa y productores de AmpC.',
   rx=('cefazolina','cefalexina'), src=('idsa_ssti14','eucast','mandell'))
ab('cefuroxima', 'Cefuroxima', 'Cefalosporinas', BL + ' Segunda generación: más estable frente a betalactamasas de H. influenzae y Moraxella.',
   'Estreptococos, SAMS, H. influenzae y Moraxella (incluso productores de betalactamasa), enterobacterias comunitarias sensibles.',
   'SARM, enterococo, Listeria, Pseudomonas, anaerobios, Serratia y Enterobacter.',
   rx=('cefuroxima',))
ab('ceftriaxona', 'Ceftriaxona y cefotaxima', 'Cefalosporinas', BL + ' Tercera generación: resiste muchas betalactamasas de gramnegativos y entra bien al sistema nervioso central.',
   'Neumococo (incluso muchos con sensibilidad disminuida a penicilina), N. meningitidis, N. gonorrhoeae, H. influenzae, Moraxella, enterobacterias comunitarias, Salmonella y Shigella, estreptococos, Leptospira y Treponema.',
   'Pseudomonas, enterococo, Listeria, SARM, anaerobios del abdomen, BLEE, carbapenemasas, y en infección invasiva por productores de AmpC inducible (Enterobacter, K. aerogenes, C. freundii) porque se selecciona resistencia.',
   rx=('ceftriaxona','cefotaxima','cefixima'), src=('idsa_men04','ats_cap19','idsa_amr26','eucast'), alias='cefixima tercera generacion')
ab('ceftazidima', 'Ceftazidima', 'Cefalosporinas', BL + ' Tercera generación con actividad contra Pseudomonas, pero débil contra grampositivos.',
   'Pseudomonas aeruginosa y enterobacterias sensibles.',
   'Grampositivos de forma útil (actividad pobre contra S. aureus), enterococo, anaerobios, BLEE, AmpC y carbapenemasas.',
   rx=('ceftazidima',), src=('eucast','idsa_hap16','mandell'))
ab('cefepima', 'Cefepima', 'Cefalosporinas', BL + ' Cuarta generación: zwitterión que entra rápido por las porinas y es estable frente a AmpC.',
   'Pseudomonas, enterobacterias incluidas las productoras de AmpC (de elección si la CIM es baja y no hay BLEE), SAMS y estreptococos.',
   'SARM, enterococo, Listeria, anaerobios, BLEE (no confiable) y carbapenemasas.',
   rx=('cefepima',), src=('idsa_amr26','idsa_hap16'))
ab('cazavi', 'Ceftazidima con avibactam', 'Cefalosporinas', BL + ' El avibactam inhibe betalactamasas de clase A (BLEE, KPC), C (AmpC) y algunas D (OXA-48), pero no las metalobetalactamasas (NDM, VIM).',
   'Enterobacterias con KPC u OXA-48, BLEE y AmpC; Pseudomonas con resistencia difícil de tratar (DTR) sin metalobetalactamasa.',
   'Metalobetalactamasas (NDM, VIM) si se da sola, Acinetobacter, grampositivos y anaerobios. Con NDM se combina con aztreonam.',
   src=('idsa_amr26','ant25'), nota='Antibiótico de reserva: úsalo con infectología y antibiograma.')
ab('ceftolozano', 'Ceftolozano con tazobactam', 'Cefalosporinas', BL + ' El ceftolozano es muy estable frente a la AmpC de Pseudomonas y poco afectado por bombas de expulsión y pérdida de porinas.',
   'Pseudomonas aeruginosa con resistencia difícil de tratar (DTR) y BLEE.',
   'Carbapenemasas (KPC, NDM, VIM), Acinetobacter, Stenotrophomonas y la mayoría de grampositivos.',
   src=('idsa_amr26',), nota='Antibiótico de reserva: úsalo con infectología y antibiograma.')
ab('cefiderocol', 'Cefiderocol', 'Cefalosporinas', BL + ' Es un sideróforo: se une al hierro y la bacteria lo mete por sus propios transportadores de hierro, así salta la barrera de porinas. Es estable frente a casi todas las carbapenemasas, incluidas NDM y VIM.',
   'Gramnegativos multirresistentes: enterobacterias con NDM, Stenotrophomonas, Pseudomonas DTR y Acinetobacter resistente a carbapenémicos (este último en combinación).',
   'Grampositivos y anaerobios.',
   src=('idsa_amr26','cefid26'), nota='Antibiótico de reserva, de disponibilidad limitada. Úsalo con infectología.')

ab('ertapenem', 'Ertapenem', 'Carbapenémicos', BL + ' Carbapenémico estable frente a BLEE y AmpC.',
   'Enterobacterias incluidas BLEE y AmpC, anaerobios, estreptococos y SAMS. Útil en BLEE fuera del tracto urinario en el paciente no crítico.',
   'Pseudomonas, Acinetobacter, enterococo, SARM y carbapenemasas.',
   rx=('ertapenem',), src=('idsa_amr26','idsa_iai10'))
ab('meropenem', 'Meropenem e imipenem', 'Carbapenémicos', BL + ' Carbapenémicos de grupo 2: además de lo del ertapenem entran a Pseudomonas y Acinetobacter.',
   'El espectro más amplio de los betalactámicos: enterobacterias con BLEE y AmpC, Pseudomonas, Acinetobacter sensible, anaerobios, estreptococos y SAMS. El imipenem tiene algo de actividad sobre E. faecalis.',
   'SARM, E. faecium, Stenotrophomonas (resistencia esperada), Legionella y atípicas, y las bacterias con carbapenemasa (KPC, NDM, VIM, OXA).',
   rx=('meropenem','imipenem-cilastatina'), src=('idsa_amr26','eucast','idsa_hap16'))
ab('aztreonam', 'Aztreonam', 'Otros betalactámicos', BL + ' Es un monobactámico: solo se une a la PBP3 de gramnegativos aerobios y no lo hidrolizan las metalobetalactamasas.',
   'Gramnegativos aerobios incluida Pseudomonas. Sirve en alergia grave a betalactámicos (no tiene reacción cruzada, salvo con ceftazidima).',
   'Grampositivos, anaerobios, Acinetobacter. Lo destruyen las BLEE, AmpC y KPC, que suelen venir junto con NDM; por eso con NDM se usa con avibactam.',
   rx=('aztreonam',), src=('idsa_amr26','eucast'))

ab('vancomicina', 'Vancomicina', 'Anti grampositivos', 'Glucopéptido: se une al extremo D-Ala-D-Ala del precursor del peptidoglicano y bloquea su incorporación a la pared. Es lentamente bactericida y no entra por la membrana externa de los gramnegativos.',
   'Grampositivos: SARM y SAMS, estafilococos coagulasa negativos, estreptococos, neumococo resistente, E. faecalis y E. faecium sensibles, y Clostridioides difficile (por vía oral).',
   'Todos los gramnegativos, enterococo resistente a vancomicina (ERV). En SAMS es inferior a oxacilina o cefazolina.',
   rx=('vancomicina',), src=('idsa_mrsa11','idsa_cdi21','aha_ie15'))
ab('linezolid', 'Linezolid', 'Anti grampositivos', 'Oxazolidinona: se une al ARN ribosomal 23S de la subunidad 50S y bloquea la formación del complejo de inicio de la síntesis proteica. Bacteriostático contra estafilococos y enterococos.',
   'SARM (neumonía incluida), ERV y estreptococos. Buena biodisponibilidad oral.',
   'Gramnegativos. Ya hay genes transferibles de resistencia en Colombia (optrA, poxtA, cfr).',
   rx=('linezolid',), src=('idsa_mrsa11','idsa_hap16','ant25'))
ab('daptomicina', 'Daptomicina', 'Anti grampositivos', 'Lipopéptido: se inserta en la membrana celular de forma dependiente de calcio, la despolariza y mata la bacteria rápidamente.',
   'SARM y SAMS (bacteriemia y endocarditis derecha), ERV y estreptococos.',
   'Neumonía (el surfactante pulmonar la inactiva) y todos los gramnegativos.',
   rx=('daptomicina',), src=('idsa_mrsa11','aha_ie15'))
ab('clindamicina', 'Clindamicina', 'Anti grampositivos', 'Lincosamida: se une a la subunidad 50S y frena la síntesis de proteínas, incluidas toxinas (por eso se suma en fascitis necrosante y choque tóxico). Bacteriostática.',
   'Estreptococos, estafilococos (incluido parte del SARM de la comunidad) y anaerobios por encima del diafragma.',
   'Gramnegativos aerobios, enterococo (resistencia esperada). Resistencia creciente en B. fragilis y estreptococos. Es el antibiótico con más riesgo relativo de C. difficile.',
   rx=('clindamicina',), src=('idsa_ssti14','idsa_iai10','eucast'), nota='En S. aureus resistente a eritromicina pide la prueba D: si es positiva hay resistencia inducible y no se debe usar.')

ab('azitromicina', 'Azitromicina y claritromicina', 'Macrólidos', 'Macrólido: se une al ARN 23S de la subunidad 50S y bloquea la salida del péptido en formación. Se concentra dentro de las células, por eso sirve contra intracelulares.',
   'Atípicas (Mycoplasma, Chlamydia, Legionella), Bordetella pertussis, H. influenzae, Moraxella, Campylobacter, Shigella y Salmonella Typhi no complicada. La claritromicina se usa en H. pylori.',
   'Enterobacterias (resistencia esperada), Pseudomonas y anaerobios del abdomen. La resistencia del neumococo y de S. pyogenes es frecuente, así que no se usa sola en neumonía grave.',
   rx=('azitromicina','claritromicina','eritromicina-lactobionato'), src=('ats_cap19','cdc_pert05','idsa_diar17','eucast'), alias='eritromicina macrolido')
ab('doxiciclina', 'Doxiciclina', 'Tetraciclinas', 'Tetraciclina: se une a la subunidad 30S y no deja que el ARNt cargado entre al ribosoma. Bacteriostática, buena entrada a las células.',
   'Rickettsia, Leptospira, Chlamydia trachomatis, Mycoplasma, Legionella, Treponema (alternativa), Borrelia, Brucella y SARM de la comunidad en piel.',
   'Pseudomonas, Proteus (resistencia esperada), enterobacterias de forma confiable. No en embarazo.',
   rx=('doxiciclina',), src=('cdc_rick16','cdc_sti21','idsa_ssti14','eucast'))
ab('tigeciclina', 'Tigeciclina', 'Tetraciclinas', 'Glicilciclina derivada de la minociclina: se une a la 30S como las tetraciclinas, pero las bombas de expulsión y la protección ribosomal la afectan menos.',
   'Muy amplio: SARM, ERV, BLEE, KPC, Acinetobacter y anaerobios.',
   'Pseudomonas y Proteus, Morganella y Providencia (resistencia esperada). Concentración baja en sangre y orina: no se recomienda en bacteriemia ni en infección urinaria.',
   src=('idsa_amr26','eucast'), nota='Antibiótico de reserva.')
ab('tmp-smx', 'Trimetoprima con sulfametoxazol', 'Otros', 'Bloquea dos pasos seguidos de la síntesis del ácido fólico: el sulfametoxazol inhibe la dihidropteroato sintetasa y la trimetoprima la dihidrofolato reductasa. Juntos son bactericidas.',
   'Stenotrophomonas, SARM de la comunidad en piel, Listeria (alternativa), Nocardia, Pneumocystis (hongo) y enterobacterias sensibles en infección urinaria.',
   'Pseudomonas, anaerobios, enterococo (in vivo) y, de forma poco confiable, S. pyogenes. Resistencia alta de E. coli en la comunidad.',
   rx=('trimetoprima-sulfametoxazol',), src=('idsa_uti11','idsa_ssti14','idsa_amr26','eucast'), alias='cotrimoxazol bactrim')
ab('ciprofloxacino', 'Ciprofloxacino', 'Quinolonas', 'Fluoroquinolona: inhibe la ADN girasa y la topoisomerasa IV, así que la bacteria no puede desenrollar ni separar su ADN. Bactericida dependiente de concentración.',
   'Gramnegativos: enterobacterias, Pseudomonas (es la única oral activa), Salmonella, Shigella y profilaxis de contactos de meningococo.',
   'Neumococo y estreptococos de forma útil, anaerobios, y gonococo y Campylobacter por resistencia muy alta. Reserva su uso: daña tendones, alarga el QT y favorece C. difficile.',
   rx=('ciprofloxacino',), src=('idsa_uti11','idsa_diar17','cdc_sti21'))
ab('levofloxacino', 'Levofloxacino y moxifloxacino', 'Quinolonas', 'Fluoroquinolonas "respiratorias": mismo mecanismo, con más afinidad por la topoisomerasa de grampositivos.',
   'Neumococo, atípicas, H. influenzae, Legionella, Stenotrophomonas (alternativa) y tuberculosis resistente. El levofloxacino también cubre Pseudomonas; el moxifloxacino algunos anaerobios.',
   'SARM de forma confiable, enterococo. El moxifloxacino no sirve en infección urinaria ni contra Pseudomonas.',
   rx=('levofloxacino','moxifloxacino'), src=('ats_cap19','who_tb22','idsa_amr26'))
ab('gentamicina', 'Gentamicina', 'Aminoglucósidos', 'Aminoglucósido: se une de forma irreversible a la subunidad 30S y causa errores de lectura; las proteínas defectuosas dañan la membrana. Bactericida dependiente de concentración. Solo entra en bacterias aerobias.',
   'Gramnegativos aerobios incluida Pseudomonas, y sinergia con un betalactámico contra enterococo y estreptococos en endocarditis.',
   'Anaerobios (resistencia esperada), estreptococos y enterococos si se da solo (resistencia de bajo nivel esperada), Stenotrophomonas y Burkholderia. Mal en abscesos y pH ácido.',
   rx=('gentamicina',), src=('aha_ie15','eucast'))
ab('amikacina', 'Amikacina', 'Aminoglucósidos', 'Aminoglucósido con una cadena lateral que lo protege de muchas enzimas modificadoras, así que conserva actividad cuando la gentamicina falla.',
   'Gramnegativos aerobios incluidos muchos resistentes a gentamicina, Pseudomonas, y micobacterias (tuberculosis resistente, Mycobacterium avium).',
   'Anaerobios, grampositivos solos, Stenotrophomonas (resistencia esperada).',
   rx=('amikacina',), src=('eucast','who_tb22'))
ab('metronidazol', 'Metronidazol', 'Otros', 'Profármaco: en anaerobios el grupo nitro se reduce a radicales que rompen el ADN. Por eso solo actúa donde casi no hay oxígeno.',
   'Anaerobios estrictos (Bacteroides, Clostridium, Prevotella), protozoos (Giardia, Trichomonas, Entamoeba) y H. pylori (en esquemas).',
   'Todos los aerobios: por eso siempre se combina en infección mixta. Hoy es tercera opción en C. difficile.',
   rx=('metronidazol','tinidazol'), src=('idsa_iai10','idsa_cdi21','acg_hp24'))
ab('nitrofurantoina', 'Nitrofurantoína', 'Otros', 'Se reduce dentro de la bacteria a intermediarios reactivos que dañan ribosomas, ADN y enzimas. Solo alcanza niveles útiles en la vejiga.',
   'Cistitis no complicada por E. coli (incluida BLEE), E. faecalis y S. saprophyticus.',
   'Pielonefritis y bacteriemia (no llega al riñón ni a la sangre), Proteus, Morganella, Providencia y Serratia (resistencia esperada), Pseudomonas.',
   rx=('nitrofurantoina',), src=('idsa_uti11','idsa_amr26','eucast'))
ab('fosfomicina', 'Fosfomicina', 'Otros', 'Inhibe la MurA, la primera enzima de la síntesis del peptidoglicano, un paso antes que los betalactámicos.',
   'Oral (trometamol): cistitis por E. coli, incluida BLEE, y E. faecalis. IV: reserva en combinación para multirresistentes.',
   'Pielonefritis con la forma oral, Klebsiella de forma confiable en la forma oral (la IDSA la reserva para E. coli), Acinetobacter.',
   rx=('fosfomicina',), src=('idsa_uti11','idsa_amr26'))
ab('colistina', 'Colistina (polimixina E)', 'Otros', 'Polimixina: catión que desplaza al calcio y magnesio del lipopolisacárido y rompe la membrana externa y luego la interna.',
   'Gramnegativos multirresistentes: Acinetobacter, Pseudomonas y enterobacterias con carbapenemasa, casi siempre en combinación.',
   'Proteus, Morganella, Providencia, Serratia y Burkholderia (resistencia esperada), grampositivos y anaerobios. Nefrotóxica y neurotóxica; mala en pulmón si es solo IV.',
   rx=('colistina',), src=('idsa_amr26','eucast'), nota='Antibiótico de reserva.')
ab('rifampicina', 'Rifampicina', 'Otros', 'Rifamicina: inhibe la ARN polimerasa dependiente de ADN de la bacteria, así que no puede transcribir sus genes.',
   'Mycobacterium tuberculosis (pilar del esquema), estafilococos en material protésico (como adyuvante) y profilaxis de contactos de meningococo y H. influenzae tipo b.',
   'Nunca sola en infección activa: la resistencia aparece en días. Enterobacterias (resistencia esperada). Induce el citocromo P450 y cambia muchos fármacos.',
   rx=('rifampicina',), src=('who_tb22','idsa_men04','eucast'))
ab('anti-tb', 'Isoniazida, pirazinamida y etambutol', 'Antituberculosos', 'Isoniazida: bloquea la síntesis de ácidos micólicos. Pirazinamida: actúa en medio ácido sobre bacilos de crecimiento lento. Etambutol: inhibe la síntesis de arabinogalactano. Con rifampicina forman el esquema HRZE.',
   'Mycobacterium tuberculosis.',
   'Cualquier otra bacteria. La pirazinamida no sirve contra M. bovis.',
   rx=('isoniazida','pirazinamida','etambutol'), src=('who_tb22',), alias='hrze rifampicina tuberculosis')

ABX = {a['id'] for a in A}

# abreviaturas para la tabla (mayoría según CLSI/EUCAST)
COD = {'penicilina':'PEN','ampicilina':'AMP','amoxi-clav':'AMC','amp-sulb':'SAM','oxacilina':'OXA','pip-tazo':'TZP','cefazolina':'CFZ','cefuroxima':'CXM','ceftriaxona':'CRO','ceftazidima':'CAZ','cefepima':'FEP','cazavi':'CZA','ceftolozano':'C/T','cefiderocol':'FDC','ertapenem':'ETP','meropenem':'MEM','aztreonam':'ATM','vancomicina':'VAN','linezolid':'LZD','daptomicina':'DAP','clindamicina':'CLI','azitromicina':'AZM','doxiciclina':'DOX','tigeciclina':'TGC','tmp-smx':'SXT','ciprofloxacino':'CIP','levofloxacino':'LVX','gentamicina':'GEN','amikacina':'AMK','metronidazol':'MTZ','nitrofurantoina':'NIT','fosfomicina':'FOF','colistina':'COL','rifampicina':'RIF','anti-tb':'HZE'}
for a in A: a['c'] = COD[a['id']]
_rx = json.load(open('public/vendor/rx/index.json', encoding='utf-8'))
RXN = {i['id']: i['n'] for i in _rx['items']}
for a in A:
    for r in a['rx']: assert r in RXN, r
    a['rxn'] = [RXN[r] for r in a['rx']]

# ---------------------------------------------------------------- bacterias
B = []
def bac(id, n, grupo, gram, morf, enf, cub, res, clave, src, alias='', amb=''):
    s = SHORT[id]
    for k, v in cub.items():
        assert k in ABX, (id, k)
        assert v[0] in 'pavr', (id, k, v)
    B.append(dict(id=id, n=n, s=s, grupo=grupo, gram=gram, morf=morf, enf=enf, cub=cub, res=res, clave=clave, src=list(src), alias=alias, amb=amb))

SHORT = {'sams':'S. aureus (SAMS)','sarm':'S. aureus (SARM)','scn':'Estafilococo coagulasa negativo','spyo':'S. pyogenes (grupo A)','sagal':'S. agalactiae (grupo B)','spneu':'Neumococo','svir':'Estreptococo viridans','efae':'E. faecalis','efaeci':'E. faecium','listeria':'Listeria','cdiff':'C. difficile','cperf':'C. perfringens','bfrag':'B. fragilis','nmen':'Meningococo','ngon':'Gonococo','mcat':'Moraxella','hinf':'H. influenzae','ecoli':'E. coli','kpneu':'K. pneumoniae','pmir':'P. mirabilis','ecloa':'Enterobacter (AmpC)','serr':'Serratia','styphi':'Salmonella Typhi','snt':'Salmonella no tifoidea','shig':'Shigella','paer':'P. aeruginosa','abau':'A. baumannii','steno':'S. maltophilia','hpyl':'H. pylori','campy':'Campylobacter','bpert':'B. pertussis','mpneu':'Mycoplasma','legio':'Legionella','ctrac':'C. trachomatis','rick':'Rickettsia','tpal':'T. pallidum','lepto':'Leptospira','mtb':'M. tuberculosis'}
# cub: {abx: 'p'|'a'|'v'|'r' o 'nivel|nota'}
bac('sams', 'Staphylococcus aureus sensible a meticilina (SAMS)', 'Cocos grampositivos', 'Grampositivo', 'Cocos en racimos; coagulasa y catalasa positivos; aerobio facultativo',
    ['Celulitis purulenta, abscesos y forúnculos', 'Bacteriemia y endocarditis de válvula nativa (también en usuarios de drogas IV, endocarditis derecha)', 'Osteomielitis y artritis séptica (la causa más frecuente)', 'Infección de herida quirúrgica y de dispositivos', 'Neumonía necrosante, sobre todo después de influenza', 'Por toxinas: intoxicación alimentaria, síndrome de piel escaldada y choque tóxico'],
    {'oxacilina':'p', 'cefazolina':'p', 'amoxi-clav':'a', 'amp-sulb':'a', 'vancomicina':'a|Inferior a oxacilina o cefazolina: úsala solo si hay alergia grave', 'clindamicina':'v|Pide la prueba D', 'tmp-smx':'a|Piel y tejidos blandos', 'doxiciclina':'a|Piel y tejidos blandos', 'linezolid':'a', 'daptomicina':'a|No en neumonía', 'penicilina':'r|Más del 90 % produce penicilinasa', 'ampicilina':'r', 'ceftazidima':'r|Actividad pobre contra estafilococos', 'aztreonam':'r', 'colistina':'r', 'metronidazol':'r', 'gentamicina':'v|Solo como sinergia, ya casi no se usa'},
    ['La sensibilidad a oxacilina (o a cefoxitina en el laboratorio) define si es SAMS o SARM.', 'En bacteriemia por S. aureus siempre busca foco profundo y endocarditis (ecocardiograma) y toma hemocultivos de control.'],
    'Si es sensible a meticilina, un betalactámico antiestafilocócico es mejor que la vancomicina.',
    ['idsa_ssti14','idsa_mrsa11','aha_ie15','eucast','murray'], alias='estafilococo dorado aureus sams mssa')
bac('sarm', 'Staphylococcus aureus resistente a meticilina (SARM)', 'Cocos grampositivos', 'Grampositivo', 'Cocos en racimos; tiene el gen mecA, que fabrica una PBP2a con baja afinidad por los betalactámicos',
    ['Del hospital: bacteriemia por catéter, neumonía asociada a ventilador, infección de herida quirúrgica', 'De la comunidad: abscesos y celulitis purulenta recurrentes, neumonía necrosante', 'Endocarditis, osteomielitis y artritis séptica'],
    {'vancomicina':'p', 'linezolid':'p|De elección en neumonía junto con vancomicina', 'daptomicina':'p|Bacteriemia y endocarditis; no en neumonía', 'tmp-smx':'a|SARM de la comunidad en piel', 'doxiciclina':'a|SARM de la comunidad en piel', 'clindamicina':'v|Pide la prueba D', 'tigeciclina':'a', 'rifampicina':'v|Solo como adyuvante en material protésico, nunca sola', 'oxacilina':'r', 'cefazolina':'r', 'ceftriaxona':'r', 'cefepima':'r', 'amoxi-clav':'r', 'pip-tazo':'r', 'meropenem':'r', 'ertapenem':'r', 'aztreonam':'r', 'colistina':'r'},
    ['Resiste a todos los betalactámicos de la lista (la ceftarolina es la excepción, no está en esta biblioteca).', 'Colombia, UCI de adultos 2025: 43 % de los S. aureus fueron resistentes a oxacilina, más que el año anterior (INS).', 'Antioquia 2025: 35,9 % en UCI, 38,3 % en hospitalización y 35,6 % en consulta ambulatoria; en UCI subió desde 25,4 % en 2018.'],
    'Cuando la vancomicina falla o la CIM es alta (2 mg/L o más), se piensa en daptomicina o linezolid según el foco. La CIM es la concentración inhibitoria mínima: la menor concentración del antibiótico que frena el crecimiento en el laboratorio, medida en miligramos por litro (mg/L).',
    ['idsa_mrsa11','idsa_hap16','ins25','ant25'], alias='mrsa sarm aureus resistente')
bac('scn', 'Estafilococos coagulasa negativos (S. epidermidis y otros)', 'Cocos grampositivos', 'Grampositivo', 'Cocos en racimos; coagulasa negativos; forman biopelícula sobre plástico y metal',
    ['Infección de catéter venoso central y bacteriemia asociada', 'Infección de prótesis articulares, válvulas protésicas, marcapasos y derivaciones ventriculares', 'Sepsis tardía en recién nacidos pretérmino', 'S. saprophyticus: cistitis en mujeres jóvenes', 'Contaminante frecuente de hemocultivos (crece en un solo frasco)'],
    {'vancomicina':'p', 'linezolid':'a', 'daptomicina':'a', 'oxacilina':'v|La mayoría resiste en el hospital', 'cefazolina':'v', 'tmp-smx':'v', 'clindamicina':'v', 'rifampicina':'a|Adyuvante en prótesis, nunca sola', 'ceftazidima':'r|Actividad pobre contra estafilococos', 'aztreonam':'r', 'colistina':'r', 'nitrofurantoina':'a|S. saprophyticus en cistitis'},
    ['Antioquia 2025: 91,3 % de S. epidermidis resistente a oxacilina en UCI neonatal y 83,3 % en UCI pediátrica.', 'Ya hay estafilococos con el gen cfr de resistencia a linezolid en Antioquia (25 S. epidermidis en 2025).'],
    'Antes de tratar, decide si es infección o contaminación: dos hemocultivos positivos con el mismo germen y un dispositivo apuntan a infección.',
    ['idsa_cvc09','ant25','murray'], alias='epidermidis coagulasa negativo saprophyticus scn')
bac('spyo', 'Streptococcus pyogenes (estreptococo del grupo A)', 'Cocos grampositivos', 'Grampositivo', 'Cocos en cadena; betahemolítico; catalasa negativo; proteína M',
    ['Faringoamigdalitis', 'Impétigo, erisipela y celulitis no purulenta', 'Fascitis necrosante y síndrome de choque tóxico estreptocócico', 'Escarlatina', 'Secuelas no supurativas: fiebre reumática y glomerulonefritis postestreptocócica'],
    {'penicilina':'p', 'ampicilina':'p', 'cefazolina':'a', 'ceftriaxona':'a', 'cefuroxima':'a', 'clindamicina':'v|Se suma en fascitis y choque tóxico para frenar la toxina', 'azitromicina':'v|Resistencia a macrólidos frecuente', 'vancomicina':'a', 'linezolid':'a', 'tmp-smx':'v|Poco confiable', 'gentamicina':'r|Resistencia esperada de bajo nivel', 'ciprofloxacino':'r'},
    ['No se ha descrito resistencia a penicilina.', 'La resistencia a macrólidos y a clindamicina varía por región: si hay alergia, pide sensibilidad.'],
    'En fascitis necrosante el tratamiento es la cirugía, con penicilina más clindamicina.',
    ['idsa_gas12','idsa_ssti14','eucast','murray'], alias='grupo a gas pyogenes estreptococo faringitis')
bac('sagal', 'Streptococcus agalactiae (estreptococo del grupo B)', 'Cocos grampositivos', 'Grampositivo', 'Cocos en cadena; betahemolítico; coloniza vagina y recto',
    ['Sepsis, neumonía y meningitis neonatal (temprana y tardía)', 'Corioamnionitis, endometritis posparto e infección urinaria en el embarazo', 'Bacteriemia, celulitis y osteomielitis en adultos mayores y diabéticos'],
    {'penicilina':'p', 'ampicilina':'p', 'cefazolina':'a|Alergia a penicilina sin anafilaxia', 'ceftriaxona':'a', 'clindamicina':'v|Solo si el antibiograma la confirma', 'vancomicina':'a|Alergia grave con resistencia a clindamicina', 'gentamicina':'r|Solo como sinergia'},
    ['Sigue sensible a penicilina; la resistencia a clindamicina y eritromicina es frecuente.'],
    'Se tamiza a la embarazada entre las semanas 36 y 37 y se da profilaxis intraparto si es positiva.',
    ['acog_gbs20','murray'], alias='gbs grupo b agalactiae neonatal')
bac('spneu', 'Streptococcus pneumoniae (neumococo)', 'Cocos grampositivos', 'Grampositivo', 'Diplococos lanceolados; alfahemolítico; cápsula polisacárida; sensible a optoquina',
    ['Neumonía adquirida en la comunidad (la causa más frecuente)', 'Otitis media aguda y sinusitis', 'Meningitis bacteriana del adulto', 'Bacteriemia y sepsis fulminante en esplenectomizados', 'Exacerbación de EPOC'],
    {'ceftriaxona':'p|Meningitis: junto con vancomicina mientras llega la sensibilidad', 'ampicilina':'p|Amoxicilina en neumonía ambulatoria y otitis', 'penicilina':'v|Según la CIM', 'levofloxacino':'a', 'vancomicina':'a|Solo en meningitis empírica o neumococo resistente', 'cefuroxima':'a', 'cefepima':'a', 'linezolid':'a', 'azitromicina':'v|Resistencia frecuente: no sola en neumonía grave', 'doxiciclina':'v', 'tmp-smx':'v', 'ciprofloxacino':'r|Actividad insuficiente', 'gentamicina':'r', 'aztreonam':'r'},
    ['La resistencia a penicilina no es por betalactamasa sino por PBP alteradas: por eso el clavulánico no agrega nada contra el neumococo.', 'El punto de corte de penicilina es mucho más bajo para meningitis que para neumonía.'],
    'En meningitis se da dexametasona antes o con la primera dosis de antibiótico.',
    ['ats_cap19','idsa_men04','aap_om13','murray'], alias='neumococo pneumoniae nac meningitis')
bac('svir', 'Estreptococos del grupo viridans (incluido el grupo S. anginosus)', 'Cocos grampositivos', 'Grampositivo', 'Cocos en cadena; alfahemolíticos; flora de boca, tubo digestivo y genitales',
    ['Endocarditis subaguda de válvula nativa', 'Caries y abscesos dentales', 'Grupo S. anginosus (milleri): abscesos cerebrales, hepáticos, pulmonares y empiema', 'Bacteriemia en neutropenia con mucositis'],
    {'penicilina':'p|La elección depende de la CIM', 'ceftriaxona':'p', 'ampicilina':'a', 'vancomicina':'a', 'clindamicina':'v', 'gentamicina':'a|Solo como sinergia en endocarditis'},
    ['En endocarditis el esquema se escoge según la CIM a penicilina.'],
    'Un viridans en hemocultivos repetidos obliga a descartar endocarditis.',
    ['aha_ie15','murray'], alias='viridans mitis anginosus milleri endocarditis')
bac('efae', 'Enterococcus faecalis', 'Cocos grampositivos', 'Grampositivo', 'Cocos en pares y cadenas cortas; crece en bilis y sal; flora intestinal',
    ['Infección urinaria, sobre todo asociada a sonda o a manipulación urológica', 'Endocarditis en adultos mayores, tras procedimientos digestivos o urológicos', 'Infección intraabdominal y de vía biliar (flora mixta), sobre todo posquirúrgica', 'Bacteriemia nosocomial e infección de herida'],
    {'ampicilina':'p', 'penicilina':'a', 'pip-tazo':'a', 'vancomicina':'a', 'linezolid':'a', 'daptomicina':'a', 'nitrofurantoina':'a|Solo cistitis', 'fosfomicina':'a|Solo cistitis', 'gentamicina':'a|Solo como sinergia con ampicilina en endocarditis', 'ceftriaxona':'r|Resistencia esperada sola; con ampicilina se usa en endocarditis', 'cefazolina':'r', 'cefepima':'r', 'ertapenem':'r', 'clindamicina':'r|Resistencia esperada', 'tmp-smx':'r|Falla in vivo', 'aztreonam':'r', 'colistina':'r', 'oxacilina':'r'},
    ['Todas las cefalosporinas tienen resistencia esperada: una cefalosporina sola no cubre enterococo.', 'La resistencia a vancomicina en E. faecalis es casi nula en Antioquia 2025 (0 a 0,1 %).'],
    'En endocarditis se usa ampicilina con ceftriaxona (la ceftriaxona satura otras PBP y hay sinergia) o con gentamicina.',
    ['aha_ie15','eucast','ant25','murray'], alias='enterococo faecalis')
bac('efaeci', 'Enterococcus faecium', 'Cocos grampositivos', 'Grampositivo', 'Cocos en pares y cadenas; más resistente que E. faecalis',
    ['Bacteriemia en UCI, pacientes oncológicos y trasplantados', 'Infección urinaria asociada a sonda', 'Infección intraabdominal posquirúrgica', 'Endocarditis (menos frecuente que E. faecalis)'],
    {'vancomicina':'v|Si es sensible', 'linezolid':'p|ERV', 'daptomicina':'p|ERV en bacteriemia, en dosis altas', 'tigeciclina':'a|No en bacteriemia', 'ampicilina':'r|La mayoría resiste', 'ceftriaxona':'r', 'cefepima':'r', 'meropenem':'r', 'clindamicina':'r', 'tmp-smx':'r', 'aztreonam':'r', 'oxacilina':'r'},
    ['Colombia, UCI de adultos 2025: 17,9 % de E. faecium resistente a vancomicina (20,9 % en 2024, INS).', 'Antioquia 2025 reporta mucho menos: 2,0 % en UCI y 4,1 % en hospitalización. La cifra cambia mucho entre regiones: revisa el antibiograma del HUS.', 'Hay genes de resistencia a linezolid (optrA, poxtA, cfr) circulando en Antioquia.'],
    'Si es ERV, la vancomicina no sirve: linezolid o daptomicina.',
    ['ins25','ant25','eucast','aha_ie15'], alias='enterococo faecium erv vre resistente vancomicina')
bac('listeria', 'Listeria monocytogenes', 'Bacilos grampositivos', 'Grampositivo', 'Bacilo corto; intracelular facultativo; movilidad en volteretas; crece en el frío de la nevera',
    ['Meningitis y romboencefalitis en mayores de 50 años, inmunosuprimidos, alcohólicos y embarazadas', 'Sepsis y meningitis neonatal', 'Infección en el embarazo: fiebre, aborto, parto pretérmino, corioamnionitis', 'Gastroenteritis febril por alimentos (lácteos sin pasteurizar, quesos blandos, embutidos)'],
    {'ampicilina':'p|Con o sin gentamicina', 'penicilina':'a', 'tmp-smx':'a|Alergia a penicilina', 'meropenem':'a', 'gentamicina':'a|Solo como sinergia', 'ceftriaxona':'r|Resistencia esperada a todas las cefalosporinas', 'cefepima':'r', 'cefazolina':'r'},
    ['Resistencia esperada a todas las cefalosporinas: por eso en meningitis de mayores de 50 años o inmunosuprimidos se agrega ampicilina al esquema empírico.'],
    'Meningitis en mayor de 50 años: ceftriaxona y vancomicina más ampicilina.',
    ['idsa_men04','eucast','murray'], alias='listeria listeriosis')
bac('cdiff', 'Clostridioides difficile', 'Anaerobios', 'Grampositivo', 'Bacilo esporulado anaerobio estricto; produce toxinas A y B',
    ['Diarrea asociada a antibióticos', 'Colitis seudomembranosa', 'Colitis fulminante y megacolon tóxico', 'Riesgo: clindamicina, cefalosporinas, quinolonas, inhibidores de bomba de protones, edad y hospitalización'],
    {'vancomicina':'p|Por vía oral, no IV', 'metronidazol':'v|Solo si no hay vancomicina oral ni fidaxomicina, en episodio no grave'},
    ['La guía IDSA/SHEA 2021 prefiere la fidaxomicina (no está en esta biblioteca) y como alternativa la vancomicina oral.', 'La vancomicina IV no llega al colon: sirve solo la oral o por enema.'],
    'Lo primero es suspender el antibiótico que lo desencadenó si se puede.',
    ['idsa_cdi21','murray'], alias='difficile colitis pseudomembranosa clostridium')
bac('cperf', 'Clostridium perfringens', 'Anaerobios', 'Grampositivo', 'Bacilo grande esporulado anaerobio; produce toxina alfa (lecitinasa)',
    ['Gangrena gaseosa (mionecrosis) tras trauma o cirugía contaminada', 'Intoxicación alimentaria por carne recalentada', 'Infección de herida y colecistitis enfisematosa'],
    {'penicilina':'p|Con clindamicina', 'clindamicina':'p|Frena la toxina', 'metronidazol':'a', 'meropenem':'a', 'pip-tazo':'a', 'amoxi-clav':'a', 'gentamicina':'r|Anaerobio: resistencia esperada'},
    ['El desbridamiento quirúrgico urgente es lo que salva la vida.'],
    'Crepitación y dolor desproporcionado en una herida: piensa en gangrena gaseosa y llama a cirugía.',
    ['idsa_ssti14','murray'], alias='perfringens gangrena gaseosa clostridium')
bac('bfrag', 'Bacteroides fragilis', 'Anaerobios', 'Gramnegativo', 'Bacilo anaerobio estricto; principal anaerobio del colon; produce betalactamasa',
    ['Infección intraabdominal: peritonitis secundaria, apendicitis perforada, abscesos', 'Abscesos pélvicos y ginecológicos', 'Pie diabético e infecciones de tejidos blandos profundas', 'Bacteriemia de foco abdominal'],
    {'metronidazol':'p', 'pip-tazo':'p', 'ertapenem':'p', 'meropenem':'p', 'amoxi-clav':'a', 'amp-sulb':'v', 'tigeciclina':'a', 'clindamicina':'v|Resistencia alta: la IDSA no la recomienda', 'levofloxacino':'v|Moxifloxacino; resistencia creciente', 'ceftriaxona':'r', 'cefepima':'r', 'ceftazidima':'r', 'gentamicina':'r|Resistencia esperada', 'amikacina':'r', 'aztreonam':'r|Resistencia esperada', 'colistina':'r|Resistencia esperada', 'vancomicina':'r'},
    ['Las cefalosporinas de tercera y cuarta generación no cubren anaerobios del abdomen: por eso se suman a metronidazol.'],
    'Ceftriaxona sola en peritonitis deja sin cubrir a B. fragilis.',
    ['idsa_iai10','eucast','murray'], alias='bacteroides anaerobio fragilis')

bac('nmen', 'Neisseria meningitidis (meningococo)', 'Cocos gramnegativos', 'Gramnegativo', 'Diplococos en grano de café; cápsula; oxidasa positivo',
    ['Meningitis en niños, adolescentes y adultos jóvenes', 'Meningococcemia con petequias y púrpura fulminante', 'Síndrome de Waterhouse-Friderichsen (hemorragia suprarrenal)'],
    {'ceftriaxona':'p', 'penicilina':'a|Si la sensibilidad lo confirma', 'ampicilina':'a', 'meropenem':'a', 'rifampicina':'a|Profilaxis de contactos', 'ciprofloxacino':'a|Profilaxis de contactos', 'tmp-smx':'r|Resistencia esperada a trimetoprima', 'vancomicina':'r'},
    ['Los contactos cercanos necesitan profilaxis (ciprofloxacino, rifampicina o ceftriaxona).'],
    'Petequias más fiebre: antibiótico ya, sin esperar la punción lumbar.',
    ['idsa_men04','eucast','murray'], alias='meningococo meningitidis neisseria')
bac('ngon', 'Neisseria gonorrhoeae (gonococo)', 'Cocos gramnegativos', 'Gramnegativo', 'Diplococos gramnegativos dentro de neutrófilos; sin cápsula',
    ['Uretritis y cervicitis', 'Enfermedad pélvica inflamatoria', 'Proctitis y faringitis', 'Infección gonocócica diseminada: artritis, tenosinovitis y pústulas', 'Conjuntivitis neonatal'],
    {'ceftriaxona':'p', 'azitromicina':'v|Ya no se usa sola', 'doxiciclina':'r|Se da para la clamidia que suele acompañar, no para el gonococo', 'ciprofloxacino':'r|Resistencia muy alta', 'penicilina':'r', 'tmp-smx':'r'},
    ['El CDC 2021 recomienda ceftriaxona sola en dosis más altas que antes, y doxiciclina si no se ha descartado clamidia.'],
    'Trata siempre a la pareja y busca sífilis y VIH.',
    ['cdc_sti21','eucast'], alias='gonococo gonorrea gonorrhoeae')
bac('mcat', 'Moraxella catarrhalis', 'Cocos gramnegativos', 'Gramnegativo', 'Diplococos gramnegativos; casi todos producen betalactamasa',
    ['Otitis media aguda y sinusitis', 'Exacerbación de EPOC', 'Neumonía en adultos mayores con enfermedad pulmonar'],
    {'amoxi-clav':'p', 'cefuroxima':'a', 'ceftriaxona':'a', 'azitromicina':'a', 'doxiciclina':'a', 'levofloxacino':'a', 'ampicilina':'r|Más del 90 % produce betalactamasa'},
    ['La amoxicilina sola falla por la betalactamasa.'],
    'Por esto, cuando falla la amoxicilina en otitis se pasa a amoxicilina con clavulánico.',
    ['aap_om13','idsa_sinus12','murray'], alias='moraxella catarrhalis')

bac('hinf', 'Haemophilus influenzae', 'Otros bacilos gramnegativos', 'Gramnegativo', 'Cocobacilo pleomórfico; necesita factores X y V; tipo b capsulado (Hib) y no tipificable',
    ['Otitis media, sinusitis y conjuntivitis (no tipificable)', 'Exacerbación de EPOC y neumonía', 'Tipo b en no vacunados: meningitis, epiglotitis, celulitis y artritis séptica en niños'],
    {'ceftriaxona':'p|Infección invasiva', 'amoxi-clav':'p|Infección respiratoria', 'ampicilina':'v|Falla si produce betalactamasa', 'cefuroxima':'a', 'azitromicina':'a', 'levofloxacino':'a', 'doxiciclina':'a', 'tmp-smx':'v', 'vancomicina':'r', 'clindamicina':'r', 'oxacilina':'r'},
    ['Una parte importante produce betalactamasa, y algunas cepas tienen PBP alteradas (BLNAR) que no responden al clavulánico.'],
    'La vacuna contra Hib hizo rara la epiglotitis en niños.',
    ['ats_cap19','idsa_sinus12','aap_om13','eucast'], alias='haemophilus influenzae hib')

bac('ecoli', 'Escherichia coli', 'Enterobacterales', 'Gramnegativo', 'Bacilo; fermenta lactosa; oxidasa negativo; flora normal del colon',
    ['Infección urinaria: cistitis, pielonefritis y prostatitis (la causa más frecuente)', 'Bacteriemia de foco urinario o biliar', 'Colangitis, colecistitis e infección intraabdominal', 'Meningitis y sepsis neonatal (cepas K1)', 'Diarrea: del viajero (enterotoxigénica) y con sangre (enterohemorrágica O157:H7, que causa síndrome hemolítico urémico)'],
    {'ceftriaxona':'p|Si es sensible (no BLEE)', 'nitrofurantoina':'p|Cistitis, incluso BLEE', 'fosfomicina':'p|Cistitis, incluso BLEE', 'tmp-smx':'v|Resistencia comunitaria alta', 'ciprofloxacino':'v', 'amoxi-clav':'v', 'ampicilina':'v|La mayoría resiste', 'cefazolina':'v', 'cefuroxima':'v', 'cefepima':'a', 'pip-tazo':'a|No en bacteriemia por BLEE', 'ertapenem':'p|BLEE fuera de la vía urinaria', 'meropenem':'p|BLEE en paciente crítico', 'gentamicina':'a', 'amikacina':'a', 'cazavi':'a|Solo con carbapenemasa KPC u OXA-48', 'colistina':'a|Solo multirresistente', 'vancomicina':'r', 'clindamicina':'r', 'linezolid':'r', 'daptomicina':'r', 'oxacilina':'r', 'penicilina':'r', 'azitromicina':'r|Resistencia esperada en enterobacterias'},
    ['Colombia, UCI 2025: 29 % de E. coli resistente a cefalosporinas de tercera generación en adultos, 27,8 % en UCI pediátrica y 18,4 a 18,7 % en neonatal (INS).', 'Antioquia 2025, fenotipo BLEE: 23,7 % en UCI, 21,5 % en hospitalización y 14,2 % ambulatoria.', 'Resistencia a carbapenémicos menor de 3 % en el país (INS 2024).'],
    'En diarrea por E. coli enterohemorrágica los antibióticos pueden aumentar el riesgo de síndrome hemolítico urémico.',
    ['idsa_uti11','idsa_amr26','idsa_iai10','idsa_diar17','ins25','ant25'], alias='e coli escherichia ivu blee')
bac('kpneu', 'Klebsiella pneumoniae', 'Enterobacterales', 'Gramnegativo', 'Bacilo grueso con cápsula mucoide; fermenta lactosa; inmóvil',
    ['Neumonía nosocomial y asociada a ventilador', 'Neumonía de la comunidad en alcohólicos (lobar, con esputo en jalea de grosella)', 'Infección urinaria, sobre todo con sonda', 'Bacteriemia por catéter y sepsis en UCI', 'Absceso hepático por cepas hipervirulentas'],
    {'ceftriaxona':'p|Si es sensible (no BLEE)', 'cefepima':'a', 'ertapenem':'p|BLEE fuera de la vía urinaria', 'meropenem':'p|BLEE en paciente crítico', 'cazavi':'p|KPC u OXA-48', 'cefiderocol':'p|NDM', 'aztreonam':'a|NDM: con avibactam o con ceftazidima-avibactam', 'pip-tazo':'v|No en bacteriemia por BLEE', 'ciprofloxacino':'v', 'levofloxacino':'v', 'tmp-smx':'v', 'gentamicina':'v', 'amikacina':'v', 'colistina':'a|Alternativa en carbapenemasa, nefrotóxica', 'tigeciclina':'a|No en bacteriemia ni en orina', 'nitrofurantoina':'v', 'ampicilina':'r|Resistencia esperada', 'penicilina':'r', 'vancomicina':'r', 'clindamicina':'r', 'oxacilina':'r'},
    ['Colombia, UCI 2025: 33,5 a 34,7 % resistente a cefalosporinas de tercera generación y 25,1 % a carbapenémicos en adultos; 19,3 % a carbapenémicos en UCI pediátrica (INS).', 'Las carbapenemasas que más circulan en Colombia son KPC y NDM, y muchas veces las dos juntas (Antioquia 2025: 58 de 246 aislamientos con KPC más NDM).', 'Si la cepa tiene NDM, la ceftazidima con avibactam sola no sirve.'],
    'Ante una Klebsiella resistente a carbapenémicos pide al laboratorio el tipo de carbapenemasa: cambia el antibiótico.',
    ['idsa_amr26','idsa_hap16','ins25','ant25','eucast'], alias='klebsiella kpc ndm blee carbapenemasa')
bac('pmir', 'Proteus mirabilis', 'Enterobacterales', 'Gramnegativo', 'Bacilo muy móvil (enjambre en el agar); ureasa positivo; no fermenta lactosa',
    ['Infección urinaria complicada, sobre todo con sonda', 'Cálculos de estruvita (la ureasa alcaliniza la orina)', 'Infección de herida y bacteriemia de foco urinario'],
    {'ampicilina':'v|A menudo sensible', 'ceftriaxona':'p', 'amoxi-clav':'a', 'cefazolina':'v', 'tmp-smx':'v', 'ciprofloxacino':'v', 'gentamicina':'a', 'pip-tazo':'a', 'ertapenem':'a', 'nitrofurantoina':'r|Resistencia esperada', 'colistina':'r|Resistencia esperada', 'doxiciclina':'r|Resistencia esperada', 'tigeciclina':'r|Resistencia esperada'},
    ['El imipenem tiene menos actividad de lo usual contra Proteus.'],
    'Una sonda que se tapa y orina alcalina con cristales: piensa en Proteus.',
    ['eucast','idsa_uti11','murray'], alias='proteus mirabilis ureasa estruvita')
bac('ecloa', 'Enterobacter cloacae y otros productores de AmpC (K. aerogenes, Citrobacter freundii)', 'Enterobacterales', 'Gramnegativo', 'Bacilos; tienen en el cromosoma una betalactamasa AmpC que se induce y se puede desreprimir durante el tratamiento',
    ['Neumonía nosocomial y asociada a ventilador', 'Infección urinaria por sonda', 'Bacteriemia por catéter', 'Infección de herida quirúrgica', 'Brotes en UCI'],
    {'cefepima':'p|Si la CIM es 8 mg/L o menos y no hay BLEE', 'meropenem':'a', 'ertapenem':'a', 'tmp-smx':'v', 'ciprofloxacino':'v', 'levofloxacino':'v', 'gentamicina':'a', 'amikacina':'a', 'cazavi':'a|KPC', 'ceftriaxona':'v|No en infección invasiva: selecciona AmpC', 'pip-tazo':'v|No en infección grave', 'ampicilina':'r|Resistencia esperada', 'amoxi-clav':'r|Resistencia esperada', 'amp-sulb':'r|Resistencia esperada', 'cefazolina':'r|Resistencia esperada', 'cefuroxima':'r'},
    ['Aunque el antibiograma diga "sensible" a ceftriaxona, en infección grave puede volverse resistente durante el tratamiento.', 'En Antioquia 2025 el complejo E. cloacae también lleva carbapenemasas KPC y NDM.'],
    'Para estos tres gérmenes la cefepima es la de elección, no la ceftriaxona.',
    ['idsa_amr26','eucast','ant25'], alias='enterobacter cloacae ampc citrobacter freundii aerogenes')
bac('serr', 'Serratia marcescens', 'Enterobacterales', 'Gramnegativo', 'Bacilo; algunas cepas hacen pigmento rojo; AmpC cromosómica de bajo riesgo de desrepresión',
    ['Neumonía nosocomial y asociada a ventilador', 'Bacteriemia por catéter', 'Infección urinaria por sonda', 'Brotes en UCI neonatal'],
    {'cefepima':'p', 'ceftriaxona':'a', 'meropenem':'a', 'ciprofloxacino':'v', 'tmp-smx':'v', 'gentamicina':'v', 'amikacina':'a', 'colistina':'r|Resistencia esperada', 'ampicilina':'r', 'amoxi-clav':'r', 'cefazolina':'r', 'cefuroxima':'r', 'nitrofurantoina':'r', 'doxiciclina':'r'},
    ['La IDSA 2026 no la incluye entre las de riesgo moderado de AmpC, a diferencia de Enterobacter.'],
    'Las polimixinas no sirven contra Serratia.',
    ['eucast','idsa_amr26','murray'], alias='serratia marcescens')
bac('styphi', 'Salmonella enterica serotipo Typhi', 'Enterobacterales', 'Gramnegativo', 'Bacilo móvil, no fermenta lactosa, produce H2S; solo infecta humanos',
    ['Fiebre tifoidea: fiebre prolongada, dolor abdominal, bradicardia relativa, roséola y esplenomegalia', 'Complicaciones: perforación y sangrado intestinal (tercera semana)', 'Portador crónico en la vesícula biliar'],
    {'ceftriaxona':'p', 'azitromicina':'p|Enfermedad no complicada', 'ciprofloxacino':'v|Sensibilidad disminuida frecuente', 'tmp-smx':'v', 'ampicilina':'v', 'meropenem':'a|Cepas extremadamente resistentes'},
    ['La resistencia a quinolonas es común en muchas regiones: pide sensibilidad.'],
    'Fiebre de más de una semana sin foco en alguien con agua o comida de riesgo: hemocultivos.',
    ['idsa_diar17','mandell'], alias='tifoidea typhi salmonella')
bac('snt', 'Salmonella no tifoidea', 'Enterobacterales', 'Gramnegativo', 'Bacilo móvil; reservorio animal (aves, huevos, reptiles)',
    ['Gastroenteritis por huevos y pollo mal cocidos', 'Bacteriemia en lactantes, adultos mayores e inmunosuprimidos', 'Aneurisma micótico y osteomielitis (en drepanocitosis)'],
    {'ceftriaxona':'p|Solo si hay que tratar', 'azitromicina':'a', 'ciprofloxacino':'v', 'tmp-smx':'v', 'ampicilina':'v'},
    ['La gastroenteritis no complicada en un adulto sano no se trata: el antibiótico alarga la portación.'],
    'Se trata en menores de 3 meses, mayores de 50 con aterosclerosis, inmunosuprimidos o si hay bacteriemia.',
    ['idsa_diar17','mandell'], alias='salmonella gastroenteritis')
bac('shig', 'Shigella', 'Enterobacterales', 'Gramnegativo', 'Bacilo inmóvil; dosis infectante muy baja; S. dysenteriae produce toxina Shiga',
    ['Disentería: diarrea con sangre y moco, fiebre y pujo', 'Convulsiones febriles en niños', 'Síndrome hemolítico urémico (S. dysenteriae tipo 1) y artritis reactiva'],
    {'azitromicina':'p', 'ceftriaxona':'p', 'ciprofloxacino':'v', 'tmp-smx':'v', 'ampicilina':'v'},
    ['La resistencia a ampicilina y a trimetoprima con sulfametoxazol es frecuente.'],
    'Diarrea con sangre en un niño con fiebre: considera Shigella.',
    ['idsa_diar17','murray'], alias='shigella disenteria')

bac('paer', 'Pseudomonas aeruginosa', 'No fermentadores', 'Gramnegativo', 'Bacilo aerobio estricto; oxidasa positivo; pigmento verde y olor dulce; vive en agua y equipos húmedos',
    ['Neumonía nosocomial y asociada a ventilador', 'Bacteriemia en neutropenia febril', 'Infección urinaria complicada y por sonda', 'Infección de quemaduras y heridas', 'Otitis externa maligna en diabéticos', 'Fibrosis quística y bronquiectasias', 'Queratitis por lentes de contacto y osteomielitis por punción en el pie a través del zapato'],
    {'cefepima':'p|Si es sensible', 'ceftazidima':'p|Si es sensible', 'pip-tazo':'p|Si es sensible', 'meropenem':'p|Si es sensible', 'ciprofloxacino':'a|Única oral', 'levofloxacino':'a', 'amikacina':'a', 'gentamicina':'v', 'aztreonam':'a', 'ceftolozano':'p|Resistencia difícil de tratar (DTR)', 'cazavi':'p|DTR sin metalobetalactamasa', 'cefiderocol':'a|DTR, o con VIM o NDM', 'colistina':'a|Último recurso', 'ampicilina':'r', 'amoxi-clav':'r', 'amp-sulb':'r', 'cefazolina':'r', 'cefuroxima':'r', 'ceftriaxona':'r', 'ertapenem':'r', 'tmp-smx':'r', 'tigeciclina':'r', 'doxiciclina':'r', 'vancomicina':'r'},
    ['Colombia, UCI de adultos 2025: hasta 22,5 % resistente a carbapenémicos (INS). En 2024 la cifra nacional fue de 33 % para meropenem y 38 % para imipenem.', 'En las Pseudomonas resistentes a carbapenémicos de Colombia predomina la carbapenemasa VIM, seguida de KPC más VIM. Con VIM no sirven ceftazidima con avibactam ni ceftolozano.', 'También resiste por pérdida de la porina OprD y por bombas de expulsión, sin carbapenemasa.'],
    'El ertapenem y la ceftriaxona no cubren Pseudomonas.',
    ['idsa_amr26','idsa_hap16','ins25','ant25','eucast'], alias='pseudomonas aeruginosa dtr vim')
bac('abau', 'Acinetobacter baumannii', 'No fermentadores', 'Gramnegativo', 'Cocobacilo aerobio estricto; oxidasa negativo; sobrevive semanas en superficies secas',
    ['Neumonía asociada a ventilador', 'Bacteriemia por catéter', 'Infección de heridas, quemaduras y trauma', 'Infección urinaria por sonda', 'Meningitis después de neurocirugía', 'Brotes en UCI'],
    {'meropenem':'p|Si es sensible', 'amp-sulb':'p|Sulbactam en dosis altas', 'cefepima':'v', 'pip-tazo':'v', 'amikacina':'v', 'ciprofloxacino':'v', 'levofloxacino':'v', 'tmp-smx':'v', 'colistina':'a|Resistente a carbapenémicos, en combinación', 'tigeciclina':'a|En combinación; no en bacteriemia', 'cefiderocol':'a|En combinación, si no hay sulbactam con durlobactam', 'ampicilina':'r|Resistencia esperada', 'amoxi-clav':'r|Resistencia esperada', 'ertapenem':'r', 'ceftriaxona':'r', 'cefazolina':'r', 'aztreonam':'r', 'doxiciclina':'r|Resistencia esperada (la minociclina sí puede servir)', 'vancomicina':'r'},
    ['Colombia, UCI de adultos 2025: 27,4 % resistente a meropenem y 27,8 % a imipenem (INS), menos que en 2024.', 'Su mecanismo típico son las oxacilinasas (OXA-23, OXA-51); algunas tienen además NDM.', 'Para A. baumannii resistente a carbapenémicos la IDSA 2026 prefiere sulbactam con durlobactam más un carbapenémico, que puede no estar disponible en tu hospital.'],
    'Cuando aparece en una UCI, el aislamiento de contacto es tan importante como el antibiótico.',
    ['idsa_amr26','cefid26','ins25','ant25','eucast'], alias='acinetobacter baumannii crab')
bac('steno', 'Stenotrophomonas maltophilia', 'No fermentadores', 'Gramnegativo', 'Bacilo aerobio; tiene dos betalactamasas propias (L1, una metalobetalactamasa, y L2)',
    ['Neumonía asociada a ventilador', 'Bacteriemia por catéter en pacientes oncológicos e inmunosuprimidos', 'Aparece después de usar carbapenémicos, que la seleccionan'],
    {'cefiderocol':'p|La IDSA 2026 lo prefiere en infección invasiva', 'tmp-smx':'a|El clásico; en infección grave, en combinación', 'levofloxacino':'a|En combinación', 'tigeciclina':'a', 'meropenem':'r|Resistencia esperada', 'ertapenem':'r', 'gentamicina':'r|Resistencia esperada', 'amikacina':'r|Resistencia esperada', 'ceftriaxona':'r'},
    ['Con la metalobetalactamasa L1 resiste a todos los carbapenémicos de forma natural.', 'La IDSA 2026 deja como alternativa el aztreonam con avibactam, de preferencia con un segundo antibiótico (el aztreonam solo no sirve: lo destruye su betalactamasa L2).', 'La evidencia para escoger el tratamiento es limitada; consulta con infectología.'],
    'Un paciente que empeora con meropenem y aparece un no fermentador: piensa en Stenotrophomonas.',
    ['idsa_amr26','cefid26','eucast','murray'], alias='stenotrophomonas maltophilia')
bac('hpyl', 'Helicobacter pylori', 'Otros bacilos gramnegativos', 'Gramnegativo', 'Bacilo espiral microaerófilo; ureasa muy potente',
    ['Gastritis crónica', 'Úlcera duodenal y gástrica', 'Adenocarcinoma gástrico', 'Linfoma MALT gástrico'],
    {'metronidazol':'a|En la cuádruple con bismuto', 'ampicilina':'a|Amoxicilina, en esquemas', 'azitromicina':'v|Claritromicina: resistencia alta, solo con sensibilidad probada', 'levofloxacino':'v|Rescate, según sensibilidad', 'doxiciclina':'r|No reemplaza a la tetraciclina del esquema'},
    ['La guía ACG 2024 prefiere la terapia cuádruple con bismuto (inhibidor de bomba, bismuto, tetraciclina y metronidazol) cuando no se conoce la sensibilidad.', 'Confirma la erradicación después del tratamiento.'],
    'La claritromicina solo entra si la sensibilidad está probada.',
    ['acg_hp24'], alias='helicobacter pylori ulcera')
bac('campy', 'Campylobacter jejuni', 'Otros bacilos gramnegativos', 'Gramnegativo', 'Bacilo curvo en forma de gaviota; microaerófilo; crece a 42 °C',
    ['Gastroenteritis por pollo mal cocido (diarrea a veces con sangre)', 'Síndrome de Guillain-Barré', 'Artritis reactiva'],
    {'azitromicina':'p', 'ciprofloxacino':'r|Resistencia muy alta', 'tmp-smx':'r|Resistencia esperada a trimetoprima'},
    ['La mayoría no necesita antibiótico.'],
    'Debilidad ascendente semanas después de una diarrea: Guillain-Barré.',
    ['idsa_diar17','eucast'], alias='campylobacter jejuni')
bac('bpert', 'Bordetella pertussis', 'Otros bacilos gramnegativos', 'Gramnegativo', 'Cocobacilo pequeño; toxina pertussis',
    ['Tos ferina: tos en accesos con estridor inspiratorio y vómito', 'Apnea y neumonía en lactantes pequeños'],
    {'azitromicina':'p', 'tmp-smx':'a|Mayores de 2 meses'},
    ['La azitromicina es la preferida en menores de 1 mes (más segura que la eritromicina por el riesgo de estenosis pilórica).'],
    'El tratamiento a tiempo corta el contagio; los contactos también reciben profilaxis.',
    ['cdc_pert05'], alias='tos ferina pertussis bordetella')

bac('mpneu', 'Mycoplasma pneumoniae', 'Atípicas e intracelulares', 'Sin pared (no se tiñe con Gram)', 'La bacteria más pequeña de vida libre; sin pared celular',
    ['Neumonía atípica en niños mayores y adultos jóvenes ("neumonía que camina")', 'Traqueobronquitis y faringitis', 'Anemia hemolítica por crioaglutininas, miringitis bulosa y eritema multiforme'],
    {'azitromicina':'p', 'doxiciclina':'p', 'levofloxacino':'a', 'penicilina':'r|No tiene pared', 'ampicilina':'r', 'ceftriaxona':'r', 'vancomicina':'r'},
    ['Sin pared, ningún betalactámico le hace nada.'],
    'Por eso en neumonía de la comunidad se suma un macrólido o una quinolona respiratoria al betalactámico.',
    ['ats_cap19','murray'], alias='mycoplasma atipica')
bac('legio', 'Legionella pneumophila', 'Atípicas e intracelulares', 'Gramnegativo (se tiñe mal)', 'Bacilo intracelular; vive en agua (torres de enfriamiento, duchas, aires acondicionados)',
    ['Neumonía grave de la comunidad (enfermedad de los legionarios) con hiponatremia, diarrea y confusión', 'Fiebre de Pontiac (cuadro gripal leve)'],
    {'azitromicina':'p', 'levofloxacino':'p', 'doxiciclina':'a', 'ceftriaxona':'r|Intracelular', 'meropenem':'r', 'ampicilina':'r'},
    ['El antígeno urinario detecta solo el serogrupo 1.'],
    'Neumonía grave con hiponatremia y diarrea: piensa en Legionella.',
    ['ats_cap19','murray'], alias='legionella legionarios')
bac('ctrac', 'Chlamydia trachomatis', 'Atípicas e intracelulares', 'Gramnegativo (no se ve con Gram)', 'Intracelular obligada; cuerpo elemental y cuerpo reticulado',
    ['Uretritis y cervicitis no gonocócica (muchas veces sin síntomas)', 'Enfermedad pélvica inflamatoria, infertilidad y embarazo ectópico', 'Perihepatitis (Fitz-Hugh-Curtis)', 'Linfogranuloma venéreo', 'Conjuntivitis y neumonía neonatal', 'Tracoma'],
    {'doxiciclina':'p', 'azitromicina':'a|En embarazo', 'levofloxacino':'a', 'ceftriaxona':'r', 'penicilina':'r'},
    ['El CDC 2021 cambió a doxiciclina como primera opción; la azitromicina queda para el embarazo o cuando la adherencia preocupa.'],
    'Trata a la pareja y busca gonococo, sífilis y VIH.',
    ['cdc_sti21'], alias='clamidia chlamydia trachomatis')
bac('rick', 'Rickettsia rickettsii (fiebre manchada)', 'Atípicas e intracelulares', 'Gramnegativo (intracelular)', 'Intracelular obligada que infecta el endotelio; la transmiten garrapatas',
    ['Fiebre manchada: fiebre, cefalea y exantema que empieza en muñecas y tobillos', 'Vasculitis con falla multiorgánica si se demora el tratamiento', 'En Colombia hay casos en zonas rurales'],
    {'doxiciclina':'p|A cualquier edad, incluso en niños', 'ceftriaxona':'r', 'azitromicina':'r|No es alternativa en fiebre manchada'},
    ['Se trata con la sospecha clínica, sin esperar la confirmación.'],
    'La demora en iniciar doxiciclina es lo que más aumenta la mortalidad.',
    ['cdc_rick16'], alias='rickettsia fiebre manchada tobia garrapata')

bac('tpal', 'Treponema pallidum', 'Espiroquetas', 'Espiroqueta (no se ve con Gram)', 'Espiroqueta delgada; no crece en cultivo; se ve en campo oscuro',
    ['Sífilis primaria (chancro indoloro), secundaria (exantema palmoplantar) y latente', 'Neurosífilis y sífilis terciaria', 'Sífilis gestacional y congénita'],
    {'penicilina':'p|Benzatínica; cristalina en neurosífilis y congénita', 'doxiciclina':'a|No en embarazo', 'ceftriaxona':'a', 'azitromicina':'r|Resistencia por mutación del 23S'},
    ['En el embarazo solo la penicilina sirve; si hay alergia, se desensibiliza.'],
    'La reacción de Jarisch-Herxheimer (fiebre y malestar en las primeras horas) no es alergia.',
    ['cdc_sti21'], alias='sifilis treponema')
bac('lepto', 'Leptospira interrogans', 'Espiroquetas', 'Espiroqueta', 'Espiroqueta con extremos en gancho; la eliminan roedores y otros animales por la orina',
    ['Leptospirosis: fiebre, mialgias fuertes en pantorrillas y sufusión conjuntival', 'Enfermedad de Weil: ictericia, falla renal y sangrado', 'Hemorragia pulmonar', 'Más casos después de lluvias e inundaciones'],
    {'doxiciclina':'p|Leve', 'penicilina':'p|Grave', 'ceftriaxona':'p|Grave', 'ampicilina':'a', 'azitromicina':'a'},
    ['Es endémica en Colombia y de notificación obligatoria.'],
    'Fiebre con dolor de pantorrillas y contacto con agua o roedores: pide pruebas de leptospira.',
    ['who_lepto03','mandell'], alias='leptospira leptospirosis weil')
bac('mtb', 'Mycobacterium tuberculosis', 'Micobacterias', 'Ácido-alcohol resistente', 'Bacilo de crecimiento muy lento; pared rica en ácidos micólicos (Ziehl-Neelsen)',
    ['Tuberculosis pulmonar', 'Tuberculosis pleural, ganglionar y miliar', 'Meningitis tuberculosa y mal de Pott (columna)', 'Coinfección con VIH'],
    {'anti-tb':'p|Con rifampicina: esquema HRZE', 'rifampicina':'p|Pilar del esquema', 'levofloxacino':'a|Tuberculosis resistente', 'linezolid':'a|Tuberculosis resistente', 'amikacina':'a|Tuberculosis resistente, ya poco usada', 'ceftriaxona':'r', 'vancomicina':'r'},
    ['La resistencia a rifampicina se detecta rápido con pruebas moleculares y cambia todo el esquema.', 'Usar una quinolona en una neumonía que en realidad es tuberculosis puede retrasar el diagnóstico y crear resistencia.'],
    'Tos de más de dos semanas: baciloscopia y prueba molecular.',
    ['who_tb22'], alias='tuberculosis tbc koch bk')

# ---------------------------------------------------------------- resistencias
R = [
 dict(id='blee', n='BLEE (betalactamasas de espectro extendido)', quien='E. coli, Klebsiella y otras enterobacterias',
      que='Enzimas (sobre todo CTX-M) que destruyen penicilinas y cefalosporinas de tercera y cuarta generación y el aztreonam. Los inhibidores las frenan, pero no de forma confiable en infección grave.',
      sirve='Cistitis: nitrofurantoína, trimetoprima con sulfametoxazol, aminoglucósido en dosis única; fosfomicina oral en E. coli. Pielonefritis: trimetoprima con sulfametoxazol o quinolona si son sensibles. Fuera de la vía urinaria: carbapenémico (ertapenem si no está crítico; meropenem o imipenem si está crítico o con albúmina baja).',
      evita='Piperacilina con tazobactam en bacteriemia (fue inferior a meropenem en el ensayo MERINO) y cefepima.',
      col='E. coli BLEE en Antioquia 2025: 23,7 % en UCI y 14,2 % ambulatoria. Resistencia a cefalosporinas de tercera generación en UCI de adultos del país en 2025: 29 % E. coli y cerca de 34 % Klebsiella (INS).',
      src=['idsa_amr26','merino18','ins25','ant25']),
 dict(id='ampc', n='AmpC inducible', quien='Enterobacter cloacae, Klebsiella aerogenes y Citrobacter freundii (riesgo moderado según IDSA 2026)',
      que='Betalactamasa del cromosoma que normalmente está apagada. Con ceftriaxona o piperacilina con tazobactam se seleccionan mutantes que la producen en exceso y la cepa "sensible" se vuelve resistente durante el tratamiento.',
      sirve='Cefepima si la CIM (concentración inhibitoria mínima, la menor concentración que frena el crecimiento, en miligramos por litro) es 8 mg/L o menos y no hay BLEE; carbapenémico si no; trimetoprima con sulfametoxazol o quinolonas si son sensibles.',
      evita='Ceftriaxona, cefotaxima y ceftazidima en infección invasiva, aunque el antibiograma diga sensible.',
      col='', src=['idsa_amr26','eucast']),
 dict(id='kpc', n='Carbapenemasa KPC (y OXA-48)', quien='Sobre todo Klebsiella pneumoniae; también E. coli, Enterobacter y Pseudomonas',
      que='Enzimas de clase A (KPC) o D (OXA-48) que destruyen los carbapenémicos. El gen viaja en plásmidos y se pasa entre especies.',
      sirve='KPC fuera de la vía urinaria: ceftazidima con avibactam (o meropenem con vaborbactam e imipenem con relebactam, si existen). Alternativas: aztreonam con avibactam, cefiderocol, eravaciclina o tigeciclina (estas dos no en bacteriemia ni orina).',
      evita='Carbapenémico solo. La colistina queda como alternativa por su toxicidad.',
      col='KPC es endémica en Colombia y la más frecuente en Klebsiella. Klebsiella resistente a carbapenémicos en UCI de adultos 2025: 25,1 % (INS). En Antioquia 2025 muchas cepas tienen KPC y NDM a la vez.',
      src=['idsa_amr26','ins25','ant25']),
 dict(id='mbl', n='Metalobetalactamasas (NDM, VIM)', quien='NDM en enterobacterias; VIM sobre todo en Pseudomonas',
      que='Carbapenemasas de clase B que usan zinc. Destruyen casi todos los betalactámicos, incluidas ceftazidima con avibactam y ceftolozano con tazobactam, pero no el aztreonam (que a su vez cae por las BLEE que suelen acompañar).',
      sirve='Enterobacterias con NDM: aztreonam con avibactam o cefiderocol; si no hay, ceftazidima con avibactam más aztreonam. Pseudomonas con VIM: cefiderocol; consulta con infectología.',
      evita='Ceftazidima con avibactam sola y ceftolozano con tazobactam.',
      col='En Colombia, después de KPC sigue NDM en enterobacterias, y en Pseudomonas predomina VIM, seguida de KPC más VIM (INS 2024, citado en el informe de Antioquia 2025).',
      src=['idsa_amr26','cefid26','ant25']),
 dict(id='dtr', n='Pseudomonas con resistencia difícil de tratar (DTR)', quien='Pseudomonas aeruginosa',
      que='No sensible a todos los betalactámicos antipseudomonas de siempre (pip-tazo, ceftazidima, cefepima, aztreonam, meropenem, imipenem) ni a quinolonas. Puede ser por porinas, bombas y AmpC, o por carbapenemasa.',
      sirve='Ceftolozano con tazobactam (preferido en neumonía), ceftazidima con avibactam o imipenem con relebactam; cefiderocol si hay metalobetalactamasa o los demás no sirven.',
      evita='Aminoglucósidos solos fuera de la vía urinaria.',
      col='Pseudomonas resistente a carbapenémicos en UCI de adultos 2025: hasta 22,5 % (INS).',
      src=['idsa_amr26','cefid26','ins25']),
 dict(id='crab', n='Acinetobacter resistente a carbapenémicos (CRAB)', quien='Acinetobacter baumannii',
      que='Sobre todo oxacilinasas (OXA-23, OXA-24/40) más pérdida de porinas y bombas. Muchas veces es resistente a casi todo.',
      sirve='La IDSA 2026 prefiere sulbactam con durlobactam más un carbapenémico en infección invasiva y deja las demás opciones solo como puente. Esas otras opciones van en combinación (ampicilina con sulbactam en dosis altas, colistina o polimixina B, minociclina, tigeciclina o cefiderocol) y se escogen con infectología.',
      evita='Monoterapia con colistina.',
      col='A. baumannii resistente a carbapenémicos en UCI de adultos 2025: 27,4 a 27,8 % (INS).',
      src=['idsa_amr26','cefid26','ins25']),
 dict(id='sarmr', n='SARM (S. aureus resistente a meticilina)', quien='Staphylococcus aureus',
      que='El gen mecA fabrica la PBP2a, que casi no se une a los betalactámicos.',
      sirve='Vancomicina, linezolid (neumonía), daptomicina (bacteriemia, no neumonía); en piel de la comunidad, trimetoprima con sulfametoxazol o doxiciclina.',
      evita='Cualquier betalactámico de esta biblioteca.',
      col='Oxacilina resistente en UCI de adultos 2025: 43 % (INS).',
      src=['idsa_mrsa11','ins25','ant25']),
 dict(id='erv', n='Enterococo resistente a vancomicina (ERV)', quien='Sobre todo Enterococcus faecium',
      que='Los genes van (vanA, vanB) cambian el extremo D-Ala-D-Ala por D-Ala-D-Lac, al que la vancomicina no se une.',
      sirve='Linezolid o daptomicina en dosis altas.',
      evita='Vancomicina.',
      col='E. faecium resistente a vancomicina en UCI de adultos 2025: 17,9 % (INS); en Antioquia 2,0 %.',
      src=['ins25','ant25','aha_ie15']),
]

LEVELS = [['p','De elección','Si la cepa es sensible, es la primera opción según la guía citada.'],
          ['a','Alternativa','Tiene actividad y se usa en alergia, en un foco concreto o como segunda línea.'],
          ['v','Según antibiograma','Actividad variable o resistencia adquirida frecuente: úsalo solo con sensibilidad confirmada.'],
          ['r','No cubre','Resistencia esperada (intrínseca), actividad insuficiente o resistencia tan frecuente que no se usa.']]

GRUPOS_B = ['Cocos grampositivos','Bacilos grampositivos','Anaerobios','Cocos gramnegativos','Enterobacterales','No fermentadores','Otros bacilos gramnegativos','Atípicas e intracelulares','Espiroquetas','Micobacterias']
for b in B: assert b['grupo'] in GRUPOS_B, b['id']
FAMS = []
for a in A:
    if a['fam'] not in FAMS: FAMS.append(a['fam'])
used = set();
for b in B: used |= set(b['src'])
for a in A: used |= set(a['src'])
for r in R: used |= set(r['src'])
for k in used: assert k in REFS, k

out = dict(version='v73-1', rev=REV, levels=LEVELS, gruposB=GRUPOS_B, fams=FAMS, refs=REFS, abx=A, bac=B, res=R,
           src='Borrador elaborado para La Ronda el 24 de diciembre de 2026. Cobertura general según espectro y guías: la sensibilidad real depende del antibiograma de cada paciente y del perfil del hospital. Sin dosis: para dosis abre la ficha del recetario.')
with open(sys.argv[1], 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
print('bacterias', len(B), 'antibioticos', len(A), 'resistencias', len(R), 'celdas', sum(len(b['cub']) for b in B), 'refs', len(used))
