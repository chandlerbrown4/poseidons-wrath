"""Build record visuals after research/peak.py. Keep the archived R1 plates intact."""
from peak import i, h, d, wall, genes
from story import iris
from plates import duel, explode, encode, labels, Image, json, Path, np, samples, contact_curve

if __name__=='__main__':
    labels['H16']='H16'
    assert np.allclose(json.loads(Path('art/profiles.json').read_text())['H16'],wall('H16',d)[0])
    for k in ('Classic','H16'):
        assert abs(samples(k,i,h)[72][0][0]-.216)<1e-9
        assert round(contact_curve(k,h,i)[1][-1],2)==(0 if k=='Classic' else 53.96)
    explode('H16').save('figures/h16-assembly.png')
    def hero(j):
        return duel(j,'Classic','H16',h,True,i)
    hero(38).resize((1200,675),Image.Resampling.LANCZOS).crop((0,23,1200,653)).save('figures/social.jpg',quality=95)
    encode('h16-hero',(hero(j) for j in range(73)),70,1200)
    encode('h16-iris',(iris(j,True,'H16',i,h) for j in range(73)),78,1200)
