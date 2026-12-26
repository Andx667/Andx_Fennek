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
	Headquarters
}

enum Andx_EFennekEchelon
{
	None,
	Squad,
	Section,
	Platoon,
	Company,
	Battalion,
	Regiment
}

[ComponentEditorProps(category: "Andx/Fennek", description: "Number plate and tactical sign, editable per vehicle in the World Editor")]
class Andx_FennekMarkingsComponentClass : ScriptComponentClass
{
}

//! Every character is its own small surface on the vehicle; this component gives each one the matching material.
class Andx_FennekMarkingsComponent : ScriptComponent
{
	[Attribute(defvalue: "123456", uiwidget: UIWidgets.EditBox, desc: "Six digits after 'Y-', spaces are ignored", category: "Number plate")]
	protected string m_sPlateNumber;

	[Attribute(defvalue: "2", uiwidget: UIWidgets.ComboBox, desc: "Symbol in the frame", enumType: Andx_EFennekSymbol, category: "Tactical sign")]
	protected Andx_EFennekSymbol m_eSymbol;

	[Attribute(defvalue: "4", uiwidget: UIWidgets.ComboBox, desc: "Unit size, shown above the frame", enumType: Andx_EFennekEchelon, category: "Tactical sign")]
	protected Andx_EFennekEchelon m_eEchelon;

	[Attribute(defvalue: "4", uiwidget: UIWidgets.EditBox, desc: "Left of the frame, for example the company. Up to 2 characters, A-Z and 0-9", category: "Tactical sign")]
	protected string m_sLeft;

	[Attribute(defvalue: "L3", uiwidget: UIWidgets.EditBox, desc: "Right of the frame, for example platoon or battalion. Up to 3 characters, A-Z and 0-9", category: "Tactical sign")]
	protected string m_sRight;

	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Black instead of white, for light paint", category: "Tactical sign")]
	protected bool m_bDarkSign;

	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Paint of this vehicle, empty = standard", params: "emat", category: "Paint")]
	protected ResourceName m_sPaint;

	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Paint of the wheel rims, empty = like the vehicle. Only used together with Paint", params: "emat", category: "Paint")]
	protected ResourceName m_sWheelPaint;

	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Picture on the sensor screen, empty = standard. For versions without a sensor", params: "emat", category: "Paint")]
	protected ResourceName m_sSensorScreen;

	//------------------------------------------------------------------------------------------------
	protected string Remap(string slot, string key)
	{
		ResourceName material;
		if (m_bDarkSign)
			material = Andx_FennekSignTable.Get(key + "_Dark");
		if (material.IsEmpty())
			material = Andx_FennekSignTable.Get(key);
		if (material.IsEmpty())
			material = Andx_FennekSignTable.Get("Sign_Blank");

		return string.Format("$remap '%1' '%2';", slot, material);
	}

	//------------------------------------------------------------------------------------------------
	protected string Character(string text, int index, string prefix)
	{
		if (index < 0 || index >= text.Length())
			return prefix + "Blank";

		return prefix + text.Substring(index, 1);
	}

	//------------------------------------------------------------------------------------------------
	protected string Clean(string text)
	{
		text.Replace(" ", "");
		text.ToUpper();
		return text;
	}

	//------------------------------------------------------------------------------------------------
	void Apply(IEntity owner)
	{
		VObject mesh = owner.GetVObject();
		if (!mesh)
			return;

		string plate = Clean(m_sPlateNumber);
		string left = Clean(m_sLeft);
		string right = Clean(m_sRight);

		string remap = Remap("Sign_Symbol", "Symbol_" + typename.EnumToString(Andx_EFennekSymbol, m_eSymbol));
		remap += Remap("Sign_Echelon", "Echelon_" + typename.EnumToString(Andx_EFennekEchelon, m_eEchelon));

		// right-aligned, so that a single character stands next to the frame
		remap += Remap("Sign_Left1", Character(left, left.Length() - 2, "Sign_"));
		remap += Remap("Sign_Left2", Character(left, left.Length() - 1, "Sign_"));

		for (int i = 0; i < 3; i++)
		{
			remap += Remap("Sign_Right" + (i + 1).ToString(), Character(right, i, "Sign_"));
		}

		for (int i = 0; i < 6; i++)
		{
			remap += Remap("Plate_Digit" + (i + 1).ToString(), Character(plate, i, "Plate_"));
		}

		if (!m_sPaint.IsEmpty())
			remap += string.Format("$remap 'Paint_Exterior' '%1';", m_sPaint);

		if (!m_sSensorScreen.IsEmpty())
			remap += string.Format("$remap 'Screen_Thermal' '%1';", m_sSensorScreen);

		owner.SetObject(mesh, remap);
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
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		SetEventMask(owner, EntityEvent.INIT);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnInit(IEntity owner)
	{
		Apply(owner);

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

#ifdef WORKBENCH
	//------------------------------------------------------------------------------------------------
	override void _WB_OnInit(IEntity owner, inout vector mat[4], IEntitySource src)
	{
		Apply(owner);
	}

	//------------------------------------------------------------------------------------------------
	//! Shows a changed value at once in the World Editor
	override bool _WB_OnKeyChanged(IEntity owner, BaseContainer src, string key, BaseContainerList ownerContainers, IEntity parent)
	{
		Apply(owner);
		return false;
	}
#endif
}
