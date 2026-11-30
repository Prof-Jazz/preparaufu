rm -rf out; B="/mnt/user-data/uploads/Desktop/Provas UFU"; D=/mnt/user-data/uploads/Downloads
for a in "$B/Prova UFU 2012 - Cancelada/PS 2012-2_Fase1Dia1_ProvaTipo1.pdf|2012-2D1" "$B/Prova UFU 2012 - Cancelada/PS 2012-2_Fase1Dia2_ProvaTipo1.pdf|2012-2D2" "$B/provas-gabaritos-1-fase-ufu-20132-51c8938be6ef3/PS20132_Prova_Fase1_Dia1.pdf|2013-2D1" "$B/provas-gabaritos-1-fase-ufu-20132-51c8938be6ef3/PS20132_Prova_Fase1_Dia2.pdf|2013-2D2" "$D/UFUQC_26931_prova.pdf|2011-2D1" "$D/UFUQC_26932_prova.pdf|2011-2D2"; do python3 recorta.py "${a%|*}" - "${a#*|}" out >/dev/null || echo ERRO $a; done
python3 -c "
import json,glob
for f in sorted(glob.glob('out/*.json')):
    M=json.load(open(f));print(f[4:],len(M),'vazias',[m['i'] for m in M if m['h']<120],'altas',[(m['i'][-6:],m['h'],m['pags']) for m in M if m['h']>2300])"
