// Lateral contour search. A and B have an exterior at right and left respectively.
// The origin of B is at (dx,dy) in A. Search all sufficiently long overlaps.
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdint>
struct Hit {float err,dx,dy,len;};
extern "C" void match(int n,int width,const float* a,const float* b,const int* sizes,
                       int minlen,int trim,float limit,Hit* out){
#pragma omp parallel for schedule(dynamic)
    for(int i=0;i<n;++i){
        auto x=a+i*width;
        int h=sizes[i];
        for(int j=0;j<n;++j){
            auto y=b+j*width;
            int k=sizes[j];
            Hit best={limit,0,0,0};
            const int shortest=std::min(h,k);
            const int required=std::min(minlen,std::max(8,int(shortest*.52)));
            for(int d=required-k;d<=h-required;++d){
                int first=std::max(0,d),last=std::min(h,k+d);
                int crop=std::min(trim,(last-first)/5);
                int start=first+crop,end=last-crop;
                int l=end-start;
                // Lower bound from a sparse set of points, followed by a full score.
                float s=0,q=0;
                for(int p=0;p<8;++p){
                    int t=start+(l-1)*p/7;
                    float z=x[t]-y[t-d];s+=z;q+=z*z;
                }
                if(q-s*s*.125f > 8*(best.err*3.2f+.006f)) continue;
                // Subtract a local reference before accumulating (roundoff).
                float ref=x[start]-y[start-d];
                s=q=0;
                for(int t=start;t<end;t++){
                    float z=(x[t]-y[t-d])-ref;s+=z;q+=z*z;
                }
                float m=s/l,e=std::max(0.f,q/l-m*m);
                float loss=e+0.04f/l;
                if(loss<best.err)best={loss,ref+m,float(d),float(last-first)};
            }
            out[i*n+j]=best;
        }
    }
}
