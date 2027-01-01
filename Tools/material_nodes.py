M=u.MaterialEditingLibrary
A=u.EditorAssetLibrary
at=u.AssetToolsHelpers.get_asset_tools()
folder='/Game/Materials'
def props(obj,**kw):
    for k,v in kw.items(): obj.set_editor_property(k,v)
    return obj

def node(kind,**kw):
    global y
    y+=160
    return props(M.create_material_expression(mat,getattr(u,'MaterialExpression'+kind),-1400,y),**kw)

def custom(code,size,**nodes):
    global row
    row+=200
    shader=M.create_material_expression(mat,u.MaterialExpressionCustom,-800,row)
    props(shader,inputs=[props(u.CustomInput(),input_name=k) for k in nodes],code=code,
          output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(size)))
    for k,v in nodes.items():
        assert M.connect_material_expressions(v,'RGBA' if k in ('Tide','Weather') else '',shader,k),k
    return shader

def output(expr,key):
    assert M.connect_material_property(expr,'',getattr(u.MaterialProperty,'MP_'+key)),key

def texture(path,kind):
    return node('TextureObject',texture=u.load_asset(path),sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+kind))

def scalar(name):
    return node('ScalarParameter',parameter_name=name,default_value=1)

def script(name):
    return (root/'Tools'/name).read_text()
