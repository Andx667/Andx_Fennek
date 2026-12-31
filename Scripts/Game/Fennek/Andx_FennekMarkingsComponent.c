enum Andx_EFennekSymbol
{
	None,
	Frame,
	Recon,
	ArmouredRecon,
	Infantry,
	MechInfantry,
	Armour,
	Artillery,
	Engineers,
	AirDefence,
	Signals,
	Medical,
	Supply,
	Headquarters,
	FDGOUltras
}

[ComponentEditorProps(category: "Andx/Fennek", description: "Number plate and tactical sign, editable per vehicle in the World Editor")]
class Andx_FennekMarkingsComponentClass : Andx_CoreMarkingsComponentClass
{
}

//! Number plate and tactical sign from Andx Core, with the symbols and the paint of the Fennek
class Andx_FennekMarkingsComponent : Andx_CoreMarkingsComponent
{
	[Attribute(defvalue: "2", uiwidget: UIWidgets.ComboBox, desc: "Symbol in the frame", enumType: Andx_EFennekSymbol, category: "Tactical sign")]
	protected Andx_EFennekSymbol m_eSymbol;

	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Paint of wheels, weapon station, kits and sensor, empty = standard", params: "emat", category: "Paint")]
	protected ResourceName m_sPaint;

	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Paint of the hull, empty = standard. It has a texture sheet of its own", params: "emat", category: "Paint")]
	protected ResourceName m_sHullPaint;

	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Paint of the wheel rims, empty = like the vehicle. Only used together with Paint", params: "emat", category: "Paint")]
	protected ResourceName m_sWheelPaint;

	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Picture on the sensor screen, empty = standard. For versions without a sensor", params: "emat", category: "Paint")]
	protected ResourceName m_sSensorScreen;

	//------------------------------------------------------------------------------------------------
	override protected string GetSymbol()
	{
		return typename.EnumToString(Andx_EFennekSymbol, m_eSymbol);
	}

	//------------------------------------------------------------------------------------------------
	override protected ResourceName GetMaterial(string key)
	{
		return Andx_FennekSignTable.Get(key);
	}

	//------------------------------------------------------------------------------------------------
	override protected string GetMore(notnull array<string> slots)
	{
		return RemapTo(slots, "Paint_Hull", m_sHullPaint) + RemapTo(slots, "Screen_Thermal", m_sSensorScreen);
	}

	//------------------------------------------------------------------------------------------------
	override protected void ApplyAll(notnull IEntity owner)
	{
		super.ApplyAll(owner);
		PaintParts(owner);
	}

	//------------------------------------------------------------------------------------------------
	//! Wheels, weapon station, weapon and sensor are separate entities and get the same paint
	protected void PaintParts(IEntity parent)
	{
		if (m_sPaint.IsEmpty() || !parent)
			return;

		IEntity child = parent.GetChildren();
		while (child)
		{
			VObject mesh = child.GetVObject();
			if (mesh && mesh.GetResourceName().Contains("/Fennek/"))
			{
				if (IsPainted(mesh))
				{
					ResourceName paint = m_sPaint;
					if (!m_sWheelPaint.IsEmpty() && mesh.GetResourceName().Contains("/Fennek_Wheel"))
						paint = m_sWheelPaint;

					child.SetObject(mesh, string.Format("$remap 'Paint_Exterior' '%1';", paint));
				}

				PaintParts(child);
			}

			child = child.GetSibling();
		}
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsPainted(VObject mesh)
	{
		string materials[256];
		int count = mesh.GetMaterials(materials);
		for (int i = 0; i < count; i++)
		{
			if (materials[i] == "Paint_Exterior")
				return true;
		}

		return false;
	}

	//------------------------------------------------------------------------------------------------
	override void EOnInit(IEntity owner)
	{
		super.EOnInit(owner);

		// parts in slots can arrive a moment later
		if (!m_sPaint.IsEmpty() && GetGame().InPlayMode())
			GetGame().GetCallqueue().CallLater(PaintParts, 1000, false, owner);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(PaintParts);

		super.OnDelete(owner);
	}
}
