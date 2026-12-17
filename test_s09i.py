import unittest
from rank_s09i import OUT, np, MODES, compatibility
from eval_s09i import read, verify
from shuffle_s09i import inverse

class TestContour(unittest.TestCase):
    def test_hashes(self):
        for k in ('pre','control_pre','results'):
            verify(k,OUT.parents[1])
        self.assertEqual(len((OUT/'frozen.sha256').read_text().splitlines()),10)

    def test_mask(self):
        # Algebraic test of missing data, not a document benchmark.
        a=np.ones((2,12,10));b=a.copy()
        q=np.zeros((2,10),bool);q[0,:5]=True
        b[:,:,5:]=-99
        x=compatibility(a,b,q)
        self.assertTrue(all(v[1]==0 for v in x))
        np.testing.assert_allclose(x,compatibility(a,a,q))

    def test_sign(self):
        a=np.zeros((1,12,10));a[:,1]=1;a[:,3]=1;a[:,-1]=-1
        d,m,c=compatibility(a,a,np.ones((1,10),bool))
        self.assertGreater(d[0],0);self.assertEqual(d[0],-m[0]);self.assertGreater(c[0],0)

    def test_relabel(self):
        r=dict(src=1,dst=2,side='R',turn=0)
        t=inverse(r,[1,0],[1,0])
        self.assertEqual(t,dict(src=2,dst=1,side='L',turn=1))
        self.assertEqual(inverse(t,[1,0],[0,1]),r)
        data=read(OUT/'shuffle.csv')
        self.assertEqual(len(data),10)
        for t in data:
            self.assertEqual(t['identical'],t['listed'])
            self.assertEqual(t['matched'],'945')

    def test_directions(self):
        directions=read(OUT/'directions.csv')
        source=read(OUT.parent/'S09h/directions.csv')
        ranks=read(OUT/'ranks.csv')
        for d,r,q in zip(directions,source,ranks,strict=True):
            for k in ('src','dst','turn','side','error','ink'):self.assertEqual(d[k],r[k])
            self.assertEqual(r['rank'],d['base'])
            self.assertEqual(q['lag'],r['guess'])
            self.assertEqual(q['base_rank'],r['piece_rank'])
            self.assertEqual(q['joint_pick'],d['joint'])
            if int(d['joint']):
                self.assertLessEqual(int(q['joint_rank']),5)
                self.assertEqual(q['joint_turn'],'1')

    def test_summary(self):
        for filename,pairname in [('metrics','pairs'),('controls','controls_pairs')]:
            pairs=read(OUT/(pairname+'.csv'))
            self.assertEqual(len(pairs),39)
            for s in read(OUT/(filename+'.csv')):
                k=s['mode']
                n=[int(r[k]) for r in pairs]
                self.assertEqual(sum(n),int(s['directions']))
                self.assertEqual(sum(v>0 for v in n),int(s['pairs']))
                self.assertEqual(n.count(2),int(s['mutual']))
                self.assertEqual(sum(n),17+int(s['gain'])-int(s['loss']))
                self.assertEqual(int(s['pairs']),9+int(s['pairs_up'])-int(s['pairs_down']))

    def test_tradeoffs(self):
        rows=read(OUT/'pairs.csv')
        self.assertEqual({(r['a'],r['b']) for r in rows if int(r['joint']) and not int(r['base'])},
                         {('7','157'),('25','48'),('59','49'),('160','119')})
        self.assertTrue(all(not int(r['base']) or int(r['joint']) for r in rows))
        self.assertTrue(all(r['joint']==r['contour'] for r in rows))

    def test_tolerance(self):
        d=read(OUT/'directions.csv')
        for s in read(OUT/'metrics.csv'):
            for k,n in [('tight',3),('directions',6),('loose',9)]:
                self.assertEqual(sum(int(r[s['mode']])>0 and abs(float(r['error']))*.21<=n+.0002 for r in d),int(s[k]))

    def test_sources(self):
        pieces=read(OUT/'pieces.csv')
        metrics={r['mode']:r for r in read(OUT/'metrics.csv')}
        self.assertEqual(list(metrics),list(MODES))
        for t in read(OUT/'coverage.csv'):
            sub=[r for r in pieces if r['mode']==t['mode']]
            self.assertEqual(len(sub),61)
            self.assertEqual(sum(int(r['matched'])>0 for r in sub),int(t['any_match']))
            self.assertEqual(sum(int(r['numbers'])>0 for r in sub),int(t['any_number']))
            self.assertEqual(sum(int(r['known']) for r in sub),132)
            self.assertEqual(int(t['hits']),11+int(metrics[t['mode']]['directions']))
            self.assertEqual(int(t['distinct']),7+int(metrics[t['mode']]['pairs']))
