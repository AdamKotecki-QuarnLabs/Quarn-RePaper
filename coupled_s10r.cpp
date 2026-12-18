#define main baseline_main
#include "layout_s10c.cpp"
#undef main
// Two-page joint search; all arms use identical budget and common initial boards.
struct Coupled:Search{
 vector<double>D;vector<pair<int,int>> pairs;int mode;
 Coupled(int n,int seed,int mode_):Search(n,2,seed),D((n+1)*(n+1)),mode(mode_){}
 double alignment(const vector<int>&a)const{double q=0;for(int i=0;i<36;i++)q+=D[a[i]*(n+1)+a[i+36]];return q;}
 double full(const vector<int>&a)const{return score(a)+(mode?12*alignment(a):0);}
 vector<int> step(vector<int>a,int steps,double t0,int&valid,int&guided){
  uniform_int_distribution<int> pos(0,71),coord(0,35),kind(0,99);uniform_real_distribution<double>u(0,1);
  double now=full(a),best=now;vector<int>b=a;valid=guided=0;
  for(int k=0;k<steps;k++){
   int m=kind(rng);vector<pair<int,int>>swaps;
   if(m<65){int i=pos(rng),j=pos(rng);if(allowed(a,i,j))swaps.push_back({i,j});}
   else if(m<85){int i=coord(rng),j=coord(rng);if(i!=j){swaps.push_back({i,j});swaps.push_back({i+36,j+36});}}
   else if(mode==2&&!pairs.empty()){
    auto p=pairs[rng()%pairs.size()];if(u(rng)<.5)swap(p.first,p.second);
    int i=find(a.begin(),a.end(),p.first)-a.begin(),j=find(a.begin(),a.end(),p.second)-a.begin();int to=(i+36)%72;
    if(allowed(a,j,to)){swaps.push_back({j,to});guided++;}
   }else{int i=coord(rng);if(allowed(a,i,i+36))swaps.push_back({i,i+36});}
   if(swaps.empty())continue;
   valid++;
   for(auto [i,j]:swaps)swap(a[i],a[j]);
   double next=full(a),delta=next-now,temp=t0*exp(-4.2*k/steps);
   if(delta>=0||u(rng)<exp(delta/temp)){now=next;if(now>best+1e-8){best=now;b=a;}}
   else for(auto it=swaps.rbegin();it!=swaps.rend();it++)swap(a[it->first],a[it->second]);
  }return canon(b);
 }
 vector<vector<int>> diverse(vector<vector<int>>a){
  sort(a.begin(),a.end(),[&](auto&x,auto&y){double d=full(x)-full(y);return abs(d)>1e-8?d>0:x<y;});
  vector<vector<int>>b;
  for(auto&x:a){bool far=true;for(auto&y:b){int d1=0,d2=0;for(int i=0;i<72;i++){d1+=x[i]!=y[i];d2+=x[i]!=y[(i+36)%72];}if(min(d1,d2)<8)far=false;}if(far){b.push_back(x);if(b.size()==3)break;}}
  for(auto&x:a)if(b.size()<3&&find(b.begin(),b.end(),x)==b.end())b.push_back(x);
  return b;
 }
};
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream in(argv[1]);int n,seed,steps,mode;in>>n>>seed>>steps>>mode;
 if(n!=64||mode<0||mode>2)return 3;Coupled s(n,seed,mode);
 for(auto&x:s.H)in>>x;for(auto&x:s.V)in>>x;for(auto&x:s.D)in>>x;
 int p;in>>p;for(int i=0;i<p;i++){int a,b;in>>a>>b;s.pairs.push_back({a,b});}if(!in)return 4;
 vector<vector<int>>pool,beam;ofstream out(argv[2]);
 for(int round=0;round<3;round++){
  pool=beam;
  int valid=0,guided=0;
  for(int k=0;k<12;k++){
   s.rng.seed(seed+100*round+k);
   auto a=round==0?s.init():beam[k%beam.size()];
   int v,g;auto b=s.step(a,steps,round==0?3.0:1.8,v,g);pool.push_back(b);valid+=v;guided+=g;
   out<<"raw "<<round<<' '<<k+1<<' '<<v<<' '<<g<<' '<<s.score(b)<<' '<<s.alignment(b)<<' '<<s.full(b);for(int x:b)out<<' '<<x;out<<'\n';
  }
  beam=s.diverse(pool);
  for(int k=0;k<(int)beam.size();k++){auto&b=beam[k];out<<"beam "<<round<<' '<<k+1<<' '<<valid<<' '<<guided<<' '<<s.score(b)<<' '<<s.alignment(b)<<' '<<s.full(b);for(int x:b)out<<' '<<x;out<<'\n';}
 }
}
