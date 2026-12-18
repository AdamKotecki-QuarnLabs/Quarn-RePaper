// Blind page optimization over ranked directional affinities. No key input.
// Compile g++ -O3 -std=c++17 layout_s10c.cpp -o layout_s10c.
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <set>
#include <vector>
using namespace std;
struct Search {
 int n, pages, slots; vector<double> H,V; vector<array<int,3>> edges; vector<vector<int>> inc; mt19937 rng;
 Search(int n_,int p,int seed):n(n_),pages(p),slots(36*p),H((n+1)*(n+1)),V(H.size()),inc(slots),rng(seed) {
  for(int s=0;s<slots;s++){int k=s%36;
   auto add=[&](int t,int dir){int e=edges.size();edges.push_back({s,t,dir});inc[s].push_back(e);inc[t].push_back(e);};
   if(k%6!=5)add(s+1,0);if(k/6!=5)add(s+6,1);
  }
 }
 double val(const vector<int>& a,int e)const{auto x=edges[e];return (x[2]?V:H)[a[x[0]]*(n+1)+a[x[1]]];}
 double score(const vector<int>&a)const{double s=0;for(int e=0;e<(int)edges.size();e++)s+=val(a,e);return s;}
 bool allowed(const vector<int>&a,int i,int j)const{return i!=j && !(a[i]==n&&a[j]==n) && (i/36==j/36 || (a[i]!=n&&a[j]!=n));}
 vector<int> init(){vector<int>a(n);iota(a.begin(),a.end(),0);shuffle(a.begin(),a.end(),rng);
  vector<int>b;int k=0;for(int p=0;p<pages;p++){vector<int> c(a.begin()+k,a.begin()+k+n/pages);k+=n/pages;while(c.size()<36)c.push_back(n);shuffle(c.begin(),c.end(),rng);b.insert(b.end(),c.begin(),c.end());}return b;}
 vector<int> canon(vector<int>a)const{if(pages==2 && lexicographical_compare(a.begin()+36,a.end(),a.begin(),a.begin()+36))rotate(a.begin(),a.begin()+36,a.end());return a;}
 vector<int> anneal(vector<int>a,int steps,double t0,int kick){
  uniform_int_distribution<int> pos(0,slots-1);uniform_real_distribution<double> u(0,1);
  for(int k=0;k<kick;k++){int i=pos(rng),j=pos(rng);if(allowed(a,i,j))swap(a[i],a[j]);}
  double now=score(a),best=now;vector<int>b=a;
  for(int k=0;k<steps;k++){
   int i=pos(rng),j=pos(rng);if(!allowed(a,i,j))continue;
   array<int,8> es{};int m=0;for(int e:inc[i])es[m++]=e;
   for(int e:inc[j])if(find(es.begin(),es.begin()+m,e)==es.begin()+m)es[m++]=e;
   double delta=0;for(int z=0;z<m;z++)delta-=val(a,es[z]);swap(a[i],a[j]);for(int z=0;z<m;z++)delta+=val(a,es[z]);
   double temp=t0*exp(-4.2*k/steps);
   if(delta>=0||u(rng)<exp(delta/temp)){now+=delta;if(now>best+1e-8){best=now;b=a;}}
   else swap(a[i],a[j]);
  }return canon(b);
 }
 vector<vector<int>> retain(vector<vector<int>> a,int width){
  sort(a.begin(),a.end(),[&](auto&x,auto&y){double d=score(x)-score(y);return abs(d)>1e-8?d>0:x<y;});
  vector<vector<int>>b;for(auto&x:a)if(find(b.begin(),b.end(),x)==b.end()){b.push_back(x);if((int)b.size()==width)break;}return b;
 }
};
int main(int argc,char**argv){
 if(argc!=4)return 2;ifstream in(argv[1]);int n,p,steps,rounds,seed;in>>n>>p>>steps>>rounds>>seed;Search s(n,p,seed);
 for(double&x:s.H)in>>x;for(double&x:s.V)in>>x;if(!in)return 3;
 vector<vector<int>> init;for(int k=0;k<12;k++)init.push_back(s.anneal(s.init(),steps,3.0,0));
 ofstream out(argv[2]),log(argv[3]);log<<"arm,round,rank,objective\n";
 for(int width:{1,3}){
  s.rng.seed(seed+100);auto beam=s.retain(init,width);
  auto report=[&](int r){for(int k=0;k<(int)beam.size();k++)log<<width<<','<<r<<','<<k+1<<','<<s.score(beam[k])<<'\n';};report(0);
  for(int iter=1;iter<=rounds;iter++){
   auto pool=beam;
   for(int k=0;k<12;k++){auto par=beam[k%beam.size()];pool.push_back(s.anneal(par,steps,1.4+(k%4)*.35,4+(k%4)*3));}
   beam=s.retain(pool,width);report(iter);
  }
  for(int k=0;k<(int)beam.size();k++){out<<width<<' '<<k+1<<' '<<s.score(beam[k]);for(int x:beam[k])out<<' '<<x;out<<'\n';}
 }
}
