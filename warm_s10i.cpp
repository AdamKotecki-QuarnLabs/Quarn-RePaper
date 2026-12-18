#define main baseline_main
#include "layout_s10c.cpp"
#undef main
int main(int argc,char**argv){
 if(argc!=3)return 2;
 ifstream in(argv[1]);int n,p,steps,rounds,seed;in>>n>>p>>steps>>rounds>>seed;Search s(n,p,seed);
 for(double&x:s.H)in>>x;for(double&x:s.V)in>>x;
 int k;in>>k;vector<vector<int>> beam(k,vector<int>(s.slots));for(auto&b:beam)for(int&x:b)in>>x;
 if(!in||k!=3)return 3;
 // Keep every parent as an eligible candidate, not a random restart.
 for(int r=0;r<rounds;r++){
  auto pool=beam;
  for(int j=0;j<12;j++)pool.push_back(s.anneal(beam[j%beam.size()],steps,1.4+(j%4)*.35,4+(j%4)*3));
  beam=s.retain(pool,3);
 }
 ofstream out(argv[2]);for(int i=0;i<beam.size();i++){out<<i+1<<' '<<s.score(beam[i]);for(int z:beam[i])out<<' '<<z;out<<'\n';}
}
