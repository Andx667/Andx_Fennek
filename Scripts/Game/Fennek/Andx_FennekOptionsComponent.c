[ComponentEditorProps(category: "Andx/Fennek", description: "Optional equipment the real vehicle does not have")]
class Andx_FennekOptionsComponentClass : ScriptComponentClass
{
}

//! Settings of one vehicle. The server also reads them from the mission header, so a server owner can switch them on for all vehicles, and tells every player the result.
class Andx_FennekOptionsComponent : ScriptComponent
{
	[Attribute("0", UIWidgets.CheckBox, desc: "Weapon sight and sensor also have a green night sight that amplifies light"), RplProp()]
	protected bool m_bNightVision;

	[Attribute("0", UIWidgets.CheckBox, desc: "The weapon sight of the KMW 1530 also has a laser rangefinder"), RplProp()]
	protected bool m_bRangefinder1530;

	//------------------------------------------------------------------------------------------------
	static Andx_FennekOptionsComponent Find(IEntity part)
	{
		if (!part || !part.GetRootParent())
			return null;

		return Andx_FennekOptionsComponent.Cast(part.GetRootParent().FindComponent(Andx_FennekOptionsComponent));
	}

	//------------------------------------------------------------------------------------------------
	bool HasNightVision()
	{
		return m_bNightVision;
	}

	//------------------------------------------------------------------------------------------------
	bool HasRangefinder1530()
	{
		return m_bRangefinder1530;
	}

	//------------------------------------------------------------------------------------------------
	//! Only on the server
	void SetOptions(bool nightVision, bool rangefinder1530)
	{
		m_bNightVision = nightVision;
		m_bRangefinder1530 = rangefinder1530;
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (!GetGame().InPlayMode() || !Replication.IsServer())
			return;

		SCR_MissionHeader header = SCR_MissionHeader.Cast(GetGame().GetMissionHeader());
		if (!header)
			return;

		// players get the values together with the vehicle
		m_bNightVision = m_bNightVision || header.m_bFennekNightVision;
		m_bRangefinder1530 = m_bRangefinder1530 || header.m_bFennekRangefinder1530;
	}
}

modded class SCR_MissionHeader
{
	[Attribute("0", UIWidgets.CheckBox, desc: "Every Fennek also has a green night sight that amplifies light", category: "Fennek")]
	bool m_bFennekNightVision;

	[Attribute("0", UIWidgets.CheckBox, desc: "Every KMW 1530 weapon station also has a laser rangefinder", category: "Fennek")]
	bool m_bFennekRangefinder1530;
}
