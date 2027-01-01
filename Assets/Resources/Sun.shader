Shader "Cloudbell/Sun"
{
    Properties
    {
        _Breeze ("Wind strength", Float) = 0
        _Surface ("Meadow layer", Float) = 0
        _Meadows ("Meadow atlas", 2D) = "white" {}
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Cull Off
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float _Breeze;
                float _Surface;
            CBUFFER_END
            float _CloudRegion;
            float _CloudTime;
            TEXTURE2D(_Meadows);
            SAMPLER(sampler_Meadows);
            struct Input { float4 vertex : POSITION; float3 normal : NORMAL; float4 color : COLOR; };
            struct Varying { float4 vertex : SV_POSITION; float3 color : COLOR; float2 uv : TEXCOORD0; };
            Varying vert(Input v)
            {
                Varying o;
                float3 positionWS = TransformObjectToWorld(v.vertex.xyz);
                float wave = sin(_CloudTime * 1.8 + positionWS.z * 1.3 + positionWS.x);
                positionWS.x += wave * _Breeze * v.vertex.y * v.vertex.y * .085;
                o.vertex = TransformWorldToHClip(positionWS);
                float3 normal = TransformObjectToWorldNormal(v.normal);
                float3 sun = normalize(float3(-.48,.85,-.39));
                float light = max(0, dot(normal, sun));
                float3 ambient = lerp(float3(.48,.44,.54),float3(.68,.76,.92),.5+normal.y*.5);
                float3 tint = ambient + light*float3(.55,.46,.32);
                float3 view = GetWorldSpaceNormalizeViewDir(positionWS);
                float rim = pow(1-saturate(dot(normal,view)),3);
                float gloss = pow(saturate(dot(normal,normalize(view+sun))),22);
                float3 glint = float3(1,.93,.85)*(rim*(.028+.10*light)+gloss*(.08+.12*v.color.r));
                if (_CloudRegion==4) tint*=float3(.7,.7,.95);
                if (_Breeze==1) tint=tint*(.72+.33*smoothstep(.08,.72,v.vertex.y))+
                    smoothstep(.3,.72,v.vertex.y)*(_CloudRegion==4 ? .38 : .07);
                float mist = smoothstep(9,62, o.vertex.w);
                float3 fog = _CloudRegion==4 ? float3(.55,.45,.73) : float3(.89,.94,.92);
                o.color = lerp(v.color.rgb*tint+glint,fog,mist*.88);
                float tile = positionWS.x < -13 ? 1 : positionWS.x > 13 ? 2 : 0;
                float2 local = positionWS.xz - float2(sign(positionWS.x)*step(13,abs(positionWS.x))*26,0);
                o.uv = (float2(tile,_CloudRegion)+.5+local/21)/float2(3,5);
                o.uv.y = 1-o.uv.y;
                if (_Surface>0)
                {
                    float value=_Surface==2 ? .74+min(.49,v.vertex.y*2.5) : v.vertex.y < -.01 ? .7 : 1;
                    o.color=float3(value,value,value);
                }
                #ifndef UNITY_COLORSPACE_GAMMA
                o.color = SRGBToLinear(o.color);
                #endif
                return o;
            }
            half4 frag(Varying i) : SV_Target
            {
                if (_Surface>0) i.color*=SAMPLE_TEXTURE2D(_Meadows,sampler_Meadows,i.uv).rgb;
                return half4(i.color,1);
            }
            ENDHLSL
        }
    }
}
