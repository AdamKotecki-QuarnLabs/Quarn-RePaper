#define main baseline_main
#include "layout_s10c.cpp"
#undef main
// Same number of swap proposals per start; fixed mode draws second position in same page.
vector<int> draw_board(Search&s,vector<int> labels,bool fixed){
 if(!fixed)return s.init();
 vector<int>a;for(int page=0;page<2;page++){vector<int>b;for(int i=0;i<s.n;i++)if(labels[i]==page)b.push_back(i);while(b.size()<36)b.push_back(s.n);shuffle(b.begin(),b.end(),s.rng);a.insert(a.end(),b.begin(),b.end());}return a;
}
vector<int> search_partition(Search&s,vector<int>a,int steps,bool fixed,int&valid){
 uniform_int_distribution<int> pos(0,s.slots-1),local(0,35);uniform_real_distribution<double>u(0,1);
 double now=s.score(a),best=now;vector<int>b=a;valid=0;
 for(int k=0;k<steps;k++){
  int i=pos(s.rng),j=fixed?i/36*36+local(s.rng):pos(s.rng);
  if(!s.allowed(a,i,j))continue;valid++;
  array<int,8> es{};int m=0;for(int e:s.inc[i])es[m++]=e;
  for(int e:s.inc[j])if(find(es.begin(),es.begin()+m,e)==es.begin()+m)es[m++]=e;
  double delta=0;for(int z=0;z<m;z++)delta-=s.val(a,es[z]);swap(a[i],a[j]);for(int z=0;z<m;z++)delta+=s.val(a,es[z]);
  double temp=3.0*exp(-4.2*k/steps);
  if(delta>=0||u(s.rng)<exp(delta/temp)){now+=delta;if(now>best+1e-8){best=now;b=a;}}
  else swap(a[i],a[j]);
 }return s.canon(b);
}
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);int n,steps,seed,fixed,k;in>>n>>steps>>seed>>fixed>>k;Search s(n,2,seed);
 for(double&x:s.H)in>>x;for(double&x:s.V)in>>x;
 vector<vector<int>>groups(k,vector<int>(n));for(auto&b:groups)for(int&x:b)in>>x;
 if(!in||n!=64||k!=3)return 3;
 ofstream out(argv[2]);
 for(int z=0;z<12;z++){s.rng.seed(seed+z);int p=z%k,valid=0;
  auto b=search_partition(s,draw_board(s,groups[p],fixed),steps,fixed,valid);
  out<<z+1<<' '<<p<<' '<<valid<<' '<<s.score(b);for(int x:b)out<<' '<<x;out<<'\n';
 }
}
