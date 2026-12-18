#define main baseline_main
#include "layout_s10c.cpp"
#undef main
// Same search budget, same proposal family; only objective changes across arms.
struct Bands:Search{
 vector<double>D,F,P;int mode;
 Bands(int n,int seed,int m):Search(n,2,seed),D((n+1)*(n+1)),F((n+1)*4),P(D.size()),mode(m){}
 double align(const vector<int>&a)const{double q=0;for(int i=0;i<36;i++)q+=D[a[i]*(n+1)+a[i+36]];return q;}
 double border(const vector<int>&a)const{double q=0;for(int p=0;p<72;p+=36)for(int k=0;k<6;k++){q+=F[4*a[p+6*k]]+F[4*a[p+6*k+5]+1]+F[4*a[p+k]+2]+F[4*a[p+30+k]+3];}return q;}
 double bands(const vector<int>&a)const{double q=0;for(int r=0;r<72;r+=6)for(int i=0;i<6;i++)for(int j=i+2;j<6;j++)q+=P[a[r+i]*(n+1)+a[r+j]];return q;}
 double full(const vector<int>&a)const{return score(a)+12*align(a)+(mode?border(a):0)+(mode==2?1.5*bands(a):0);}
 vector<int> step(vector<int>a,int steps,double t0,int&valid){
  uniform_int_distribution<int> pos(0,71),coord(0,35),kind(0,99);uniform_real_distribution<double>u(0,1);
  double now=full(a),best=now;vector<int>b=a;valid=0;
  for(int k=0;k<steps;k++){
   int m=kind(rng);vector<pair<int,int>>swaps;vector<int>old;
   if(m<60){int i=pos(rng),j=pos(rng);if(allowed(a,i,j))swaps.push_back({i,j});}
   else if(m<80){int i=coord(rng),j=coord(rng);if(i!=j){swaps.push_back({i,j});swaps.push_back({i+36,j+36});}}
   else if(m<95){int i=coord(rng);if(allowed(a,i,i+36))swaps.push_back({i,i+36});}
   else{int dy=coord(rng)%6,dx=coord(rng)%6;if(dy||dx){old=a;for(int i=0;i<72;i++){int p=i/36*36,r=i%36/6,c=i%6;a[p+((r+dy)%6)*6+(c+dx)%6]=old[i];}}}
   if(swaps.empty()&&old.empty())continue;
   valid++;
   for(auto [i,j]:swaps)swap(a[i],a[j]);
   double next=full(a),delta=next-now,temp=t0*exp(-4.2*k/steps);
   if(delta>=0||u(rng)<exp(delta/temp)){now=next;if(now>best+1e-8){best=now;b=a;}}
   else if(!old.empty())a=move(old);else for(auto it=swaps.rbegin();it!=swaps.rend();it++)swap(a[it->first],a[it->second]);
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
 if(n!=64||mode<0||mode>2)return 3;Bands s(n,seed,mode);
 for(double&x:s.H)in>>x;for(double&x:s.V)in>>x;for(double&x:s.D)in>>x;for(double&x:s.F)in>>x;for(double&x:s.P)in>>x;
 if(!in)return 4;
 vector<vector<int>>pool,beam;ofstream out(argv[2]);
 for(int round=0;round<3;round++){
  pool=beam;int count=0;
  for(int k=0;k<12;k++){
   s.rng.seed(seed+100*round+k);
   auto a=round==0?s.init():beam[k%beam.size()];
   int v;auto b=s.step(a,steps,round==0?3.0:1.8,v);pool.push_back(b);count+=v;
   out<<"raw "<<round<<' '<<k+1<<' '<<v<<' '<<s.score(b)<<' '<<s.align(b)<<' '<<s.border(b)<<' '<<s.bands(b)<<' '<<s.full(b);for(int x:b)out<<' '<<x;out<<'\n';
  }
  beam=s.diverse(pool);
  for(int k=0;k<(int)beam.size();k++){auto&b=beam[k];out<<"beam "<<round<<' '<<k+1<<' '<<count<<' '<<s.score(b)<<' '<<s.align(b)<<' '<<s.border(b)<<' '<<s.bands(b)<<' '<<s.full(b);for(int x:b)out<<' '<<x;out<<'\n';}
 }
}
